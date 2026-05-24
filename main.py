import json
import logging
from logging import Logger
import sys
from argparse import ArgumentParser, Namespace
from src_code.utils.quick_retr import quick_init_pack, retr_sim_and_out_data
from src_code.simulation.system_setup import initialise_system
from src_code.simulation.min_equil import run_npt, run_nvt
from pathlib import Path


data_args = [
    ("--npt_steps", int, "npt_steps", "The number of steps for NPT."),
    ("--nvt_steps", int, "nvt_steps", "The number of steps for NVT."),
    ("--temp", float, "temperature_K", "The temperature in Kelvins."),
    ("--pres", float, "pressure_bar", "The pressure in bars."),
    ("--fric", float, "friction_inv_ps", "The friction coeff in inv ps."),
    ("--dt", float, "dt_ps", "The timestep in ps."),
    ("--data_freq", int, "data_freq", "The frequency of recording data.")
]
an_plot_args = [
    ("--rdf", "Calc/Plot the Radial Distrubution function"),
    ("--visco", "Calc/Plot the shear viscosity"),
    ("--ion_cond_ne", "Calc/Plot the Nernst-Einstein conductivity"),
    ("--ion_cond_gk", "Calc/Plot the Green-Kubo conductivity"),
    ("--diffus", "Calc/Plot the self-diffusion coefficient"),
    ("--trfnum_ne", "Calc/Plot the Nernst-Einstein transference number"),
    ("--trfnum_gk", "Calc/Plot the Green-Kubo transference number"),
    ("--msd", "Calc/Plot the Mean Squared Displacement"),
    ("--haven", "Calc/Plot the Haven ratio"),
]
all_des = ["dma", "dmpu", "fnma", "tmu"]


def execute_prepare(
    config_path: str, active_json: str, logger: Logger
) -> None:
    """
    The preparation stage for creating molecules and setting up the system.
    Parameters:
    - config_path: The path to the configuration file.
    - active_json: The path to the active JSON file which is used in pipeline
    - logger: The logger for logging messages.
    """
    logger.info("Creating molecules...")
    quick_init_pack(config_path, active_json)


def execute_simulate(
    config_path: str, active_json: str, logger: Logger, args: Namespace
) -> None:
    """
    The simulation stage for running NPT and NVT simulations.
    Parameters:
    - config_path: The path to the configuration file.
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
    except FileNotFoundError:
        logger.critical("Active JSON not found, run 'prepare' stage")
        sys.exit(1)
    logger.info("Retrieving the data...")
    data_sim, data_out_path = retr_sim_and_out_data(active_json)
    logger.info("Initialising system...")
    pos, intge = initialise_system(
        active_json,
        force_field="openff-2.3.0.offxml"
    )
    for flag, val_type, val_key, help_text in data_args:
        attr_name = flag.lstrip("-")
        user_val = getattr(args, attr_name)
        if user_val is None:
            setattr(args, attr_name, active_data["simulation"][val_key])
        else:
            active_data["simulation"][val_key] = user_val
            with open(active_json, "w") as f:
                json.dump(active_data, f, indent=4)
    logger.info("Starting NPT...")
    masses, npt_pos, new_config = run_npt(
        data_out_path["npt_csv"], intge, pos, data_sim["data_freq"],
        data_sim["temperature_K"], data_sim["pressure_bar"],
        data_sim["friction_inv_ps"], data_sim["dt_ps"],
        data_sim["npt_steps"], active_json
    )
    logger.info("Starting NVT...")
    run_nvt(
        data_out_path["nvt_dcd"], data_out_path["npt_csv"],
        intge, npt_pos, masses, data_sim["data_freq"],
        data_sim["temperature_K"], data_sim["friction_inv_ps"],
        data_sim["dt_ps"], data_sim["nvt_steps"], new_config,
        calc_stress_tensor=args.stress,
        stress_path=data_out_path["npz_visco"],
        calc_ionic_current=args.ion_cond,
        ionic_current_path=data_out_path["npz_cond"]
    )
    logger.info("Simulation completed.")


def execute_analyse(
    config_path: str, active_json: str, logger: Logger, args: Namespace
) -> None:
    # coming soon: implement the analysis functions
    pass


def execute_plot(
    config_path: str, active_json: str, logger: Logger, args: Namespace
) -> None:
    # coming soon: implement the plotting functions
    pass


def main():
    parser = ArgumentParser(
        description="The unified interface for running the programme."
    )
    subparsers = parser.add_subparsers(
        dest="command", help="The subcommand help", required=True
    )
    parser_all = subparsers.add_parser(
        "run_all", help="Run the full pipeline sequentially"
    )
    parser_all.add_argument(
        "--config", type=str, required=True,
        help="The path to the config file (required)."
    )
    parser_prep = subparsers.add_parser(
        "prepare", help="The command for preparation of molecules"
    )
    parser_prep.add_argument(
        "--config", type=str, required=True,
        help="The path to the config file (required)."
    )
    parser_sim = subparsers.add_parser(
        "simulate", help="The command for NPT and NVT simulations"
    )
    parser_sim.add_argument(
        "--config", type=str, required=True,
        help="The path to the config file (required)."
    )
    parser_an = subparsers.add_parser(
        "analyse", help="The command for performing analysis"
    )
    parser_an.add_argument(
        "--config", type=str, required=True,
        help="The path to the config file (required)."
    )
    parser_an.add_argument(
        "--acf", action="store_true",
        help="Calculate and save the autocorrelation function."
    )
    parser_an.add_argument(
        "--cn", action="store_true",
        help="Calculate and save the coordination number."
    )
    parser_all.add_argument(
        "--acf", action="store_true",
        help="Calculate and save the autocorrelation function."
    )
    parser_all.add_argument(
        "--cn", action="store_true",
        help="Calculate and save the coordination number."
    )
    parser_plot = subparsers.add_parser(
        "plot", help="The command for plotting"
    )
    parser_plot.add_argument(
        "--config", type=str, required=True,
        help="The path to the config file (required)."
    )
    for flag, val_type, val_key, help_text in data_args:
        parser_sim.add_argument(flag, type=val_type, help=help_text)
        parser_all.add_argument(flag, type=val_type, help=help_text)
    parser_sim.add_argument(
        "--stress", action="store_true",
        help="Calculate and save stress tensor."
    )
    parser_sim.add_argument(
        "--ion_cond", action="store_true",
        help="Calculate and save ionic current."
    )
    parser_all.add_argument(
        "--stress", action="store_true",
        help="Calculate and save stress tensor."
    )
    parser_all.add_argument(
        "--ion_cond", action="store_true",
        help="Calculate and save ionic current."
    )
    for flag, help_text in an_plot_args:
        parser_an.add_argument(flag, action="store_true", help=help_text)
        parser_plot.add_argument(flag, action="store_true", help=help_text)
        parser_all.add_argument(flag, action="store_true", help=help_text)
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

    def downgrade_openff_msg(record: logging.LogRecord):
        msg = record.getMessage()
        if "applied to topology atom index" in msg:
            record.levelno = logging.DEBUG
            record.levelname = "DEBUG"
        return True
    logging.getLogger().addFilter(downgrade_openff_msg)
    logger = logging.getLogger(__name__)
    if args.command == "prepare":
        execute_prepare(args.config, active_json, logger)
    elif args.command == "simulate":
        execute_simulate(args.config, active_json, logger, args)
    elif args.command == "analyse":
        # TODO: Implement the analysis functions
        # and replace the print statements
        execute_analyse(args.config, active_json, logger, args)
    elif args.command == "plot":
        # TODO: Implement the plotting functions
        # and replace the print statements
        execute_plot(args.config, active_json, logger, args)
    elif args.command == "run_all":
        logger.info("--- Running the full pipeline sequentially ---")
        execute_prepare(args.config, active_json, logger)
        execute_simulate(args.config, active_json, logger, args)
        execute_analyse(args.config, active_json, logger, args)
        execute_plot(args.config, active_json, logger, args)
        logger.info("--- Full pipeline completed ---")


if __name__ == "__main__":
    main()
