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
    ("--msd", "Calc/Plot the Mean Squared Displacement"),
    ("--acf", "Calc/Plot the Autocorrelation function"),
    ("--ion_cond_ne", "Calc/Plot the Nernst-Einstein conductivity"),
    ("--ion_cond_gk", "Calc/Plot the Green-Kubo conductivity"),
    ("--visco_gk", "Calc/Plot the Green-Kubo viscosity"),
    ("--diffus", "Calc/Plot the self-diffusion coefficient"),
    ("--trfnum_ne", "Calc/Plot the Nernst-Einstein transference number"),
    ("--trfnum_gk", "Calc/Plot the Green-Kubo transference number"),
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
                    sys.exit(1)
    except FileNotFoundError:
        logger.critical("Active JSON not found, run 'prepare' stage")
        sys.exit(1)
    logger.info("Initialising system...")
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
    logger.info("Simulation completed.")


def execute_analyse(
    config_path: str, active_json: str, logger: Logger, args: Namespace
) -> None:
    """
    The analysis stage for calculating the properties.
    Parameters:
    - config_path: The path to the configuration file.
    - active_json: The path to the active JSON file which is used in pipeline
    - logger: The logger for logging messages.
    - args: The CLI arguments containing flags to obtain desired properties
    """
    # coming soon: implement the analysis functions
    pass


def execute_plot(
    config_path: str, active_json: str, logger: Logger, args: Namespace
) -> None:
    """
    The plotting stage for running NPT and NVT simulations.
    Parameters:
    - config_path: The path to the configuration file.
    - active_json: The path to the active JSON file which is used in pipeline
    - logger: The logger for logging messages.
    - args: The CLI arguments containing flags to plot desired properties
    """
    # coming soon: implement the plotting functions
    pass


def add_simulation_args(parsers: list) -> None:
    """
    The helper function to accept simulation flags.
    Parameters:
    - parsers: The list of parsers to which add arguments.
    """
    for parser in parsers:
        for flag, val_type, val_key, help_text in data_args:
            parser.add_argument(flag, type=val_type, help=help_text)
        parser.add_argument(
            "--stress", action="store_true",
            help="Calculate and save stress tensor."
        )
        parser.add_argument(
            "--ion_cond", action="store_true",
            help="Calculate and save ionic current."
        )


def add_an_plot_args(parsers: list) -> None:
    """
    The helper function to accept analysis and plotting flags.
    Parameters:
    - parsers: The list of parsers to which add arguments.
    """
    for parser in parsers:
        if not any(a.dest == "acf" for a in parser._actions):
            parser.add_argument(
                "--acf", action="store_true",
                help="Calculate and save the autocorrelation function."
            )
        if not any(a.dest == "cn" for a in parser._actions):
            parser.add_argument(
                "--cn", action="store_true",
                help="Calculate and save the coordination number."
            )
        for flag, help_text in an_plot_args:
            if not any(a.dest == flag.lstrip("-") for a in parser._actions):
                parser.add_argument(flag, action="store_true", help=help_text)


def main():
    base_parser = ArgumentParser(add_help=False)
    base_parser.add_argument(
        "--config", type=str, required=True,
        help="The path to the config file (required)."
    )
    parser = ArgumentParser(
        description="The unified interface for running the programme."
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
        name: subparsers.add_parser(name, help=desc, parents=[base_parser]) for name, desc in commands.items()
    }
    add_simulation_args([p["simulate"], p["sweep"], p["run_all"]])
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
    elif args.command == "sweep":
        logger.info("--- Running simulation, analysis and plotting ---")
        execute_simulate(args.config, active_json, logger, args)
        execute_analyse(args.config, active_json, logger, args)
        execute_plot(args.config, active_json, logger, args)
        logger.info("--- Sweep completed ---")
    elif args.command == "run_all":
        logger.info("--- Running the full pipeline sequentially ---")
        execute_prepare(args.config, active_json, logger)
        execute_simulate(args.config, active_json, logger, args)
        execute_analyse(args.config, active_json, logger, args)
        execute_plot(args.config, active_json, logger, args)
        logger.info("--- Full pipeline completed ---")


if __name__ == "__main__":
    main() 
