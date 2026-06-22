import sys
import json
import logging
from pathlib import Path
from logging import Logger
from argparse import ArgumentParser, Namespace, RawDescriptionHelpFormatter
from src_code.utils.vol_csv import load_csv_scalar
from src_code.utils.quick_retr import quick_init_pack, retr_sim_and_out_data
from src_code.simulation.system_setup import initialise_system
from src_code.simulation.min_equil import run_npt, run_nvt
from src_code.analysis.diffusion import calc_diffusion, calc_msd
from src_code.analysis.conductivity import (
    calc_gk_conductivity, calc_haven_ratio, calc_ne_conductivity
)
from src_code.analysis.viscosity import calc_gk_viscosity
from src_code.analysis.rdf import calc_rdf_and_cn
from src_code.analysis.transf_num import transf_number_ne
from src_code.plotting.diffusion import plot_msd
from src_code.plotting.fft_autocorr import plot_autocorr
from src_code.plotting.rdf import plot_rdf
from src_code.plotting.conductivity import plot_gk_conductivity
from src_code.plotting.viscosity import plot_gk_viscosity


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
an_plot_args = [
    ("--rdf",
     "The flag deciding whether to calc/plot the RDF (default: False)"),
    ("--msd",
     "The flag deciding whether to calc/plot the MSD (default: False)"),
    ("--ion_cond_gk",
     "The flag deciding whether to calc/plot the GK conductivity (default: False)"),
    ("--visco_gk",
     "The flag deciding whether to calc/plot the GK viscosity (default: False)"),
]
an_args = [
    ("--cn", 
     "The flag deciding whether to calculate the coordination number (default: False)"),
    ("--trfnum_ne",
     "The flag deciding whether to calculate the NE transference number (default: False)"),
    ("--haven", "The flag deciding whether to calculate the Haven ratio (default: False)"),
    ("--ion_cond_ne",
     "The flag deciding whether to calculate the NE conductivity (default: False)"),
    ("--diffus",
     "The flag deciding whether to calculate the self-diffusion coefficient (default: False)"),
]
plot_args = [
    ("--acf_visco",
     "The flag deciding whether to plot the ACF of a stress tensor (default: False)"),
    ("--acf_conduc",
     "The flag deciding whether to plot the ACF of an ionic current (default: False)")
]
all_des = ["dma", "dmpu", "fnma", "tmu"]


def add_sim_only_args(parsers: list) -> None:
    """
    The helper function to accept only simulation flags.
    Parameters:
    - parsers: The list of parsers to which add arguments.
    """
    for parser in parsers:
        for flag, val_type, val_key, help_text in data_args:
            parser.add_argument(flag, type=val_type, help=help_text)
        parser.add_argument(
            "--stress", action="store_true",
            help="The flag deciding whether to calculate stress tensor (default: False)"
        )
        parser.add_argument(
            "--ion_cond", action="store_true",
            help="The flag deciding whether to calculate ionic current (default: False)"
        )


def add_an_plot_args(parsers: list) -> None:
    """
    The helper function to accept analysis and plotting flags.
    Parameters:
    - parsers: The list of parsers to which add arguments.
    """
    for parser in parsers:
        parser.add_argument(
            "--select", type=str, default=None,
            help="Residue name for diffusion selection (e.g. LIT)"
        )
        parser.add_argument(
            "--rdf_pair", type=str, nargs=2, default=None,
            help="Two residue names for RDF pair, (e.g. --rdf_pair LIT TFS)"
        )
        for flag, help_text in an_plot_args:
            parser.add_argument(flag, action="store_true", help=help_text)


def add_an_only_args(parsers: list) -> None:
    """
    The helper function to accept only analysis flags.
    Parameters:
    - parsers: The list of parsers to which add arguments.
    """
    for parser in parsers:
        parser.add_argument(
            "--start_frac", type=float, default=0.1,
            help="Fraction of frames to start linear fit"
        )
        parser.add_argument(
            "--end_frac", type=float, default=0.9,
            help="Fraction of frames to end linear fit"
        )
        for flag, help_text in an_args:
            parser.add_argument(flag, action="store_true", help=help_text)


def add_plot_only_args(parsers: list) -> None:
    """
    The helper function to accept only plotting flags.
    Parameters:
    - parsers: The list of parsers to which add arguments.
    """
    for parser in parsers:
        for flag, help_text in plot_args:
            parser.add_argument(
                flag, action="store_true", help=help_text
            )


def execute_prepare(
    config_path: str, active_json: str
) -> None:
    """
    The preparation stage for creating molecules and setting up the system.
    Parameters:
    - config_path: The path to the configuration file.
    - active_json: The path to the active JSON file which is used in pipeline
    - logger: The logger for logging messages.
    """
    quick_init_pack(config_path, active_json)


def execute_simulate(
    active_json: str, logger: Logger, args: Namespace
) -> None:
    """
    The simulation stage for running NPT and NVT simulations.
    Parameters:
    - active_json: The path to the active JSON file which is used in pipeline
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
    logger.info("Retrieving the data...")
    data_sim, data_out_path = retr_sim_and_out_data(active_json)
    logger.info("Starting NPT...")
    masses, npt_pos = run_npt(
        data_out_path["npt_csv"], intge, pos,
        data_sim["data_freq"], data_sim["temperature_K"],
        data_sim["pressure_bar"], data_sim["friction_inv_ps"],
        data_sim["dt_ps"], data_sim["npt_steps"]
    )
    logger.info("NPT completed...")
    logger.info("Starting NVT...")
    run_nvt(
        data_out_path["nvt_dcd"], data_out_path["npt_csv"],
        intge, npt_pos, masses, data_sim["data_freq"],
        data_sim["temperature_K"], data_sim["friction_inv_ps"],
        data_sim["dt_ps"], data_sim["nvt_steps"], active_json,
        calc_stress_tensor=args.stress,
        stress_path=data_out_path["npz_stress_raw"],
        calc_ionic_current=args.ion_cond,
        ionic_current_path=data_out_path["npz_curr_raw"]
    )
    logger.info("NVT completed...")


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
    cfg = active_json
    if args.msd or args.diffus:
        if not args.select:
            logger.error("--msd/--diffus requires --select <resname>")
            sys.exit(1)
        logger.info(f"Calculating MSD for {args.select}")
        calc_msd(cfg, args.select)
    if args.diffus:
        logger.info(f"Calculating self-diffusion coefficient of {args.select}")
        calc_diffusion(
            cfg, args.select, args.start_frac, args.end_frac
        )
    if args.rdf:
        if not args.rdf_pair:
            logger.error("--rdf requires --rdf_pair <SEL1> <SEL2>")
            sys.exit(1)
        logger.info(f"Calculating RDF for {args.rdf_pair}")
        calc_rdf_and_cn(cfg, args.rdf_pair, find_coord_num=args.cn)
    if args.visco_gk:
        logger.info("Calculating GK viscosity")
        calc_gk_viscosity(
            cfg,
            stress_components=["P_xy", "P_xz", "P_yz"],
            start_frac=args.start_frac,
            end_frac=args.end_frac
        )
    if args.ion_cond_gk:
        logger.info("Calculating GK conductivity")
        calc_gk_conductivity(
            cfg,
            ionic_components=["J_x", "J_y", "J_z"],
            start_frac=args.start_frac,
            end_frac=args.end_frac
        )
    if args.ion_cond_ne or args.trfnum_ne:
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
        if args.ion_cond_ne:
            logger.info("Calculating NE conductivity")
            calc_ne_conductivity(
                cfg, ion_diffusions=ion_diffs,
                ion_counts=ion_nums, ion_charges=ion_chs
            )
        if args.trfnum_ne:
            logger.info("Calculating the NE transference number")
            transf_number_ne(
                cfg, ion_diffusions=ion_diffs,
                ion_counts=ion_nums, ion_charges=ion_chs
            )
    if args.haven:
        logger.info("Calculating Haven ratio")
        ne_data = load_csv_scalar(
            active_data["output"]["an_csv"], "ne_conductivity_S_m"
        )
        gk_data = load_csv_scalar(
            active_data["output"]["an_csv"], "gk_conductivity_S_m"
        )
        calc_haven_ratio(cfg, ne_data, gk_data)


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
    if args.msd:
        if not args.select:
            logger.error("--msd plot requires --select <resname>")
            sys.exit(1)
        logger.info(f"Plotting MSD for {args.select}")
        plot_msd(active_json, args.select)
    if args.rdf:
        if not args.rdf_pair:
            logger.error("--rdf plot requires --rdf_pair <SEL1> <SEL2>")
            sys.exit(1)
        logger.info(f"Plotting RDF for {args.rdf_pair}")
        plot_rdf(active_json, args.rdf_pair)
    if args.acf_visco:
        logger.info("Plotting ACF of the stress tensor")
        plot_autocorr(active_json, mode="viscosity")
    if args.acf_conduc:
        logger.info("Plotting ACF of the ionic current")
        plot_autocorr(active_json, mode="conductivity")
    if args.ion_cond_gk:
        logger.info("Plotting running electrolytic conductivity")
        plot_gk_conductivity(active_json)
    if args.visco_gk:
        logger.info("Plotting running shear viscosity")
        plot_gk_viscosity(active_json)


def main():
    base_parser = ArgumentParser(add_help=False)
    base_parser.add_argument(
        "--config", type=str, required=True,
        help="The path to the JSON config file (required)"
    )
    epilogue_text = """
    Acronyms used: RDF = Radial Distribution Function
    ACF = Autocorrelation Function MSD = Mean Squared Displacement
    GK = Green-Kubo NE = Nernst-Einstein
    """
    parser = ArgumentParser(
        description="The unified interface for running the programme",
        epilog=epilogue_text,
        formatter_class=RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(
        dest="command", help="The subcommand help", required=True
    )
    commands = {
        "run_all": "Run the full pipeline sequentially",
        "sweep": "Skip preparation and run the pipeline",
        "prepare": "The command for preparation of molecules",
        "simulate": "The command for NPT and NVT simulations",
        "analyse": "The command for performing analysis",
        "plot": "The command for plotting"
    }
    p = {
        name: subparsers.add_parser(name, help=desc, epilog=epilogue_text, parents=[base_parser]) for name, desc in commands.items()
    }
    add_sim_only_args([p["simulate"], p["sweep"], p["run_all"]])
    add_an_plot_args([p["analyse"], p["plot"], p["run_all"], p["sweep"]])
    add_an_only_args([p["analyse"], p["sweep"], p["run_all"]])
    add_plot_only_args([p["plot"], p["sweep"], p["run_all"]])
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
        execute_prepare(args.config, active_json)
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
        execute_prepare(args.config, active_json)
        execute_simulate(active_json, logger, args)
        execute_analyse(active_json, logger, args)
        execute_plot(active_json, logger, args)
        logger.info(f"{'=' * 5} Full pipeline completed {'=' * 5}")


if __name__ == "__main__":
    main()
