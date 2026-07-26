import sys
import json
import logging
from pathlib import Path
from logging import Logger
from typing import Literal
from textwrap import dedent
from argparse import ArgumentParser, Namespace, RawDescriptionHelpFormatter
from src.utils.vol_csv import load_csv_scalar, calc_vol_nm3
from src.utils.quick_retr import (
    quick_init_pack, retr_sim_and_out_data, parse_rdf_pair
)
from src.simulation.system_setup import initialise_system
from src.simulation.min_equil import run_npt, run_nvt
from src.analysis.diffusion import calc_diffusion, calc_msd
from src.analysis.conductivity import (
    calc_gk_conductivity, calc_haven_ratio,
    calc_ne_conductivity, find_conductivity
)
from src.analysis.viscosity import calc_gk_viscosity, find_viscosity
from src.analysis.rdf import calc_rdf_and_cn
from src.analysis.transf_num import transf_number_ne
from src.plotting.diffusion import plot_msd
from src.plotting.fft_autocorr import plot_autocorr
from src.plotting.rdf import plot_rdf
from src.plotting.conductivity import plot_gk_conductivity
from src.plotting.viscosity import plot_gk_viscosity


data_args = [
    ("--npt_steps", int, "npt_steps",
     "The number of steps for NPT (default: 100000)"),
    ("--nvt_steps", int, "nvt_steps",
     "The number of steps for NVT (default: 100000)"),
    ("--temp", float, "temperature_K",
     "The temperature [K] (default: 298.15)"),
    ("--pres", float, "pressure_bar",
     "The pressure [bar] (default: 1.0)"),
    ("--fric", float, "friction_inv_ps",
     "The friction coefficient [inv ps] (default: 1.0)"),
    ("--dt", float, "dt_ps",
     "The timestep [ps] (default: 0.002)"),
    ("--data_freq", int, "data_freq",
     "The frequency of recording data (default: 100)")
]


def add_sim_only_args(parsers: list) -> None:
    """
    The helper function to accept only simulation flags.
    Parameters:
    - parsers: The list of parsers to which add arguments.
    """
    for parser in parsers:
        for flag, val_type, val_key, help_text in data_args:
            parser.add_argument(flag, type=val_type, help=help_text)


def add_count_arg(parsers: list, mode: Literal["prepare", "simulate"]) -> None:
    """
    The helper function to specify the prep_count OR sim_count
    """
    for parser in parsers:
        if mode == "prepare":
            parser.add_argument(
                "--prep_count", type=int, required=True,
                help="The preparation count for the random seed of packmol"
            )
        else:
            parser.add_argument(
                "--sim_count", type=int, required=True,
                help="The simulation count for NPT random seed"
            )


def add_an_plot_args(parsers: list) -> None:
    """
    The helper function to accept analysis and plotting flags.
    Parameters:
    - parsers: The list of parsers to which add arguments.
    """
    for parser in parsers:
        parser.add_argument(
            "--rdf_pair", type=str, nargs=2, default=None,
            help="Two residue names for RDF pair. For specific atoms, use RES:ATOM (e.g. --rdf_pair LIT TFS:N1)"
        )


def execute_prepare(
    config_path: str, active_json: str, prep_number: int
) -> None:
    """
    The preparation stage for creating molecules and setting up the system.
    Parameters:
    - config_path: The path to the configuration file.
    - active_json: The path to the active JSON file which is used in pipeline.
    - prep_number: The preparation count for random seed in packmol.
    """
    quick_init_pack(config_path, active_json, prep_number)


def execute_simulate(
    active_json: str, logger: Logger, args: Namespace
) -> None:
    """
    The simulation stage for running NPT and NVT simulations.
    Parameters:
    - active_json: The path to the active JSON file which is used in pipeline.
    - logger: The logger for logging messages.
    - args: The CLI arguments containing user
    overrides for simulation parameters.
    """
    try:
        with open(active_json, "r") as f:
            active_data = json.load(f)
            for mol in active_data["molecules"]:
                if (not Path(mol["pdb_path"]).is_file() or not
                        Path(mol["sdf_path"]).is_file()):
                    logger.critical("Individual PDB or SDF not found")
                    sys.exit(1)
    except FileNotFoundError:
        logger.critical("Active JSON not found, run 'prepare' stage")
        sys.exit(1)
    logger.info(f"{'=' * 5} Initialising system {'=' * 5}")
    pos, intge = initialise_system(
        active_json,
        force_field="openff-2.3.0.offxml"
    )
    changed = False
    for flag, val_type, val_key, help_text in data_args:
        attr_name = flag.lstrip("-")
        user_val = getattr(args, attr_name)
        if user_val is not None:
            active_data["simulation"][val_key] = user_val
            changed = True
    if changed:
        with open(active_json, "w") as f:
            json.dump(active_data, f, indent=4)
    logger.info(f"{'=' * 5} Retrieving the data {'=' * 5}")
    data_sim, data_out_path = retr_sim_and_out_data(active_json)
    logger.info(f"{'=' * 5} Starting NPT {'=' * 5}")
    masses, npt_pos, npt_vels = run_npt(
        data_out_path["npt_csv"], intge, pos, data_sim["data_freq"],
        data_sim["temperature_K"], data_sim["pressure_bar"],
        data_sim["friction_inv_ps"], data_sim["dt_ps"],
        data_sim["npt_steps"], args.sim_count
    )
    logger.info(f"{'=' * 5} NPT completed {'=' * 5}")
    logger.info(f"{'=' * 5} Calculating mean equilibrated volume {'=' * 5}")
    mean_vol_nm3 = calc_vol_nm3(data_out_path["npt_csv"], active_json)
    logger.info(f"{'=' * 5} Starting NVT {'=' * 5}")
    run_nvt(
        data_out_path["nvt_dcd"], intge, npt_pos, masses, npt_vels,
        data_sim["data_freq"], data_sim["temperature_K"],
        data_sim["friction_inv_ps"], data_sim["dt_ps"], data_sim["nvt_steps"],
        npt_mean_vol=mean_vol_nm3, stress_path=data_out_path["npz_stress_raw"],
        ionic_current_path=data_out_path["npz_curr_raw"],
        checkpoint_path=data_out_path["nvt_chk"]
    )
    logger.info(f"{'=' * 5} NVT completed {'=' * 5}")


def execute_analyse(
    active_json: str, logger: Logger, args: Namespace
) -> None:
    """
    The analysis stage for calculating the properties.
    Parameters:
    - active_json: The path to the active JSON file which is used in pipeline
    - logger: The logger for logging messages.
    - args: The CLI arguments containing flags to obtain desired properties
    """
    with open(active_json, "r") as f:
        active_data = json.load(f)
    for mol in active_data["molecules"]:
        resname = mol["resname"]
        logger.info(f"{'=' * 5} Calculating MSD for {resname} {'=' * 5}")
        calc_msd(active_json, resname)
        logger.info(f"{'=' * 5} Calculating self-diffusion for {resname} {'=' * 5}")
        calc_diffusion(active_json, resname)
    logger.info(f"{'=' * 5} Calculating GK viscosity {'=' * 5}")
    calc_gk_viscosity(active_json, stress_components=["P_xy", "P_xz", "P_yz"])
    logger.info(f"{'=' * 5} Calculating GK conductivity {'=' * 5}")
    calc_gk_conductivity(active_json, ionic_components=["J_x", "J_y", "J_z"])
    if args.rdf_pair:
        processed_pair = parse_rdf_pair(args.rdf_pair)
        logger.info(
            f"{'=' * 5} Calculating RDF for {processed_pair} {'=' * 5}"
        )
        calc_rdf_and_cn(active_json, processed_pair, find_coord_num=True)
    else:
        logger.warning(
            "--rdf_pair not provided, skipping RDF and CN calculation"
        )


def execute_plot(
    active_json: str, logger: Logger, args: Namespace
) -> None:
    """
    The plotting stage for plotting the properties.
    Parameters:
    - active_json: The path to the active JSON file which is used in pipeline
    - logger: The logger for logging messages.
    - args: The CLI arguments containing flags to plot desired properties
    """
    with open(active_json, "r") as f:
        active_data = json.load(f)
    for mol in active_data["molecules"]:
        resname = mol["resname"]
        logger.info(f"{'=' * 5} Plotting MSD for {resname} {'=' * 5}")
        plot_msd(active_json, resname)
    logger.info(f"{'=' * 5} Plotting ACF of the stress tensor {'=' * 5}")
    plot_autocorr(active_json, mode="stress")
    logger.info(f"{'=' * 5} Plotting ACF of the ionic current {'=' * 5}")
    plot_autocorr(active_json, mode="current")
    logger.info(f"{'=' * 5} Plotting running electrolytic conductivity {'=' * 5}")
    plot_gk_conductivity(active_json)
    logger.info(f"{'=' * 5} Plotting running shear viscosity {'=' * 5}")
    plot_gk_viscosity(active_json)
    if args.rdf_pair:
        processed_pair = parse_rdf_pair(args.rdf_pair)
        logger.info(f"{'=' * 5} Plotting RDF for {processed_pair} {'=' * 5}")
        plot_rdf(active_json, processed_pair)
    else:
        logger.warning("--rdf_pair not provided, skipping RDF plotting")


def execute_finalise(
    active_json: str, logger: Logger
) -> None:
    """
    The extraction of start_frac and end_frac for acquiring final properties.
    Parameters:
    - active_json: The path to the active JSON file which is used in pipeline
    - logger: The logger for logging messages.
    """
    print("=" * 50)
    print("ALL PLOTS GENERATED! Please inspect your results directory.")
    print("=" * 50)
    start_visco = float(input("Input the start fraction for viscosity: "))
    end_visco = float(input("Input the end fraction for viscosity: "))
    start_cond = float(input("Input the start fraction for conductivity: "))
    end_cond = float(input("Input the end fraction for conductivity: "))
    if not (0 <= start_visco < end_visco <= 1) or not (0 <= start_cond < end_cond <= 1):
        logger.error("Invalid fractions: must have 0 <= start < end <= 1")
        sys.exit(1)
    logger.info(
        f"Acquiring final viscosity in range {start_visco}-{end_visco}"
    )
    logger.info(
        f"Acquiring final conductivity in range {start_cond}-{end_cond}"
    )
    find_viscosity(active_json, start_visco, end_visco)
    find_conductivity(active_json, start_cond, end_cond)
    with open(active_json, "r") as f:
        active_data = json.load(f)
    ion_diffs = {}
    ion_nums = {}
    ion_chs = {}
    for ion_type in active_data["molecules"]:
        if ion_type["charge"] != 0:
            ion_name = ion_type["resname"]
            ion_diffs[ion_name] = load_csv_scalar(
                active_data["output"]["an_csv"],
                f"{ion_name}_diffusion_m2_s"
            )
            ion_nums[ion_name] = ion_type["number"]
            ion_chs[ion_name] = ion_type["charge"]
    logger.info("Calculating NE conductivity")
    calc_ne_conductivity(
        active_json, ion_diffusions=ion_diffs,
        ion_counts=ion_nums, ion_charges=ion_chs
    )
    logger.info("Calculating the NE transference number")
    transf_number_ne(
        active_json, ion_diffusions=ion_diffs,
        ion_counts=ion_nums, ion_charges=ion_chs
    )
    logger.info("Calculating Haven ratio")
    ne_data = load_csv_scalar(
        active_data["output"]["an_csv"], "ne_conductivity_S_m"
    )
    gk_data = load_csv_scalar(
        active_data["output"]["an_csv"], "gk_conductivity_S_m"
    )
    calc_haven_ratio(active_json, ne_data, gk_data)


def main():
    base_parser = ArgumentParser(add_help=False)
    base_parser.add_argument(
        "--config", type=str, required=True,
        help="The path to the JSON config file (required)"
    )
    epilogue_text = dedent("""
    Acronyms used: RDF = Radial Distribution Function
    ACF = Autocorrelation Function MSD = Mean Squared Displacement
    GK = Green-Kubo NE = Nernst-Einstein
    """).strip()
    parser = ArgumentParser(
        description="The unified interface for running the programme",
        epilog=epilogue_text,
        formatter_class=RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(
        dest="command", help="The subcommand help", required=True
    )
    commands = {
        "run_all": "The command for running the full pipeline sequentially",
        "sweep": "The command for skipping preparation and running the pipeline",
        "prepare": "The command for preparation and packing of molecules",
        "simulate": "The command for NPT and NVT simulations",
        "analyse": "The command for performing analysis",
        "plot": "The command for plotting properties",
        "finalise": "The command for acquiring final properties"
    }
    p = {
        name: subparsers.add_parser(name, help=desc, epilog=epilogue_text, parents=[base_parser]) for name, desc in commands.items()
    }
    add_count_arg([p["prepare"], p["run_all"]], mode="prepare")
    add_count_arg([p["simulate"], p["sweep"], p["run_all"]], mode="simulate")
    add_sim_only_args([p["simulate"], p["sweep"], p["run_all"]])
    add_an_plot_args([p["analyse"], p["plot"], p["run_all"], p["sweep"]])
    args = parser.parse_args()
    origin_path = Path(args.config)
    if origin_path.is_file():
        with open(args.config, "r") as f:
            config_data = json.load(f)
    else:
        print(f"CRITICAL: Config file {args.config} not found")
        sys.exit(1)
    syst_name = config_data["system_name"]
    dir_path = Path(*origin_path.parts[1:3])
    active_log = str(Path("results") / dir_path / f"{syst_name}.log")
    active_json = str(Path("results") / dir_path / "active.json")
    logging.basicConfig(
        filename=active_log,
        filemode="a",
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    logging.getLogger("openff").setLevel(logging.WARNING)
    logger = logging.getLogger(__name__)
    if args.command == "prepare":
        logger.info(f"{'=' * 5} Starting preparation {'=' * 5}")
        execute_prepare(args.config, active_json, prep_number=args.prep_count)
        logger.info(f"{'=' * 5} Preparation completed {'=' * 5}")
    elif args.command == "simulate":
        logger.info(f"{'=' * 5} Starting simulation {'=' * 5}")
        execute_simulate(active_json, logger, args)
        logger.info(f"{'=' * 5} Simulation completed {'=' * 5}")
    elif args.command == "analyse":
        logger.info(f"{'=' * 5} Starting analysis {'=' * 5}")
        execute_analyse(active_json, logger, args)
        logger.info(f"{'=' * 5} Analysis completed {'=' * 5}")
    elif args.command == "plot":
        logger.info(f"{'=' * 5} Starting plotting {'=' * 5}")
        execute_plot(active_json, logger, args)
        logger.info(f"{'=' * 5} Plotting completed {'=' * 5}")
    elif args.command == "sweep":
        logger.info(f"{'=' * 5} Starting sweep {'=' * 5}")
        execute_simulate(active_json, logger, args)
        execute_analyse(active_json, logger, args)
        execute_plot(active_json, logger, args)
        logger.info(f"{'=' * 5} Sweep completed {'=' * 5}")
    elif args.command == "run_all":
        logger.info(f"{'=' * 5} Starting full pipeline {'=' * 5}")
        execute_prepare(args.config, active_json, prep_number=args.prep_count)
        execute_simulate(active_json, logger, args)
        execute_analyse(active_json, logger, args)
        execute_plot(active_json, logger, args)
        logger.info(f"{'=' * 5} Full pipeline completed {'=' * 5}")
    elif args.command == "finalise":
        logger.info(f"{'=' * 5} Starting finalisation {'=' * 5}")
        execute_finalise(active_json, logger)
        logger.info(f"{'=' * 5} Finalisation completed {'=' * 5}")


if __name__ == "__main__":
    main()
