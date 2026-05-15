from argparse import ArgumentParser
import json
import sys
from src_code.utils.quick_retr import quick_init_pack, retr_sim_and_out_data
from src_code.simulation.system_setup import initialise_system
from src_code.simulation.min_equil import run_npt, run_nvt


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


def main():
    parser = ArgumentParser(
        description="The unified interface for running the programme."
    )
    parser_prep = subparsers = parser.add_subparsers(
        dest="command", help="The subcommand help", required=True
    )
    subparsers.add_parser(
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
    parser_plot = subparsers.add_parser(
        "plot", help="The command for plotting"
    )
    parser_plot.add_argument(
        "--config", type=str, required=True,
        help="The path to the config file (required)."
    )
    for flag, val_type, val_key, help_text in data_args:
        parser_sim.add_argument(flag, type=val_type, help=help_text)
    for flag, help_text in an_plot_args:
        parser_an.add_argument(flag, action="store_true", help=help_text)
        parser_plot.add_argument(flag, action="store_true", help=help_text)
    args = parser.parse_args()
    try:
        with open(args.config, "r") as f:
            config_data = json.load(f)
    except FileNotFoundError:
        print(f"CRITICAL ERROR: Config file {args.config} not found")
        sys.exit(1)
    if args.command == "prepare":
        print("Creating molecules...")
        config = quick_init_pack(args.config)
        print("Retrieve the data...")
        data_sim, data_out_path = retr_sim_and_out_data(config)
    elif args.command == "simulate":
        print("Initialisation...")
        pos, intge = initialise_system(
            config,
            force_field="openff-2.3.0.offxml"
        )
        for flag, val_type, val_key, help_text in data_args:
            attr_name = flag.lstrip("-")
            user_val = getattr(args, attr_name)
            if user_val is None:
                setattr(args, attr_name, config_data["simulation"][val_key])
            else:
                config_data["simulation"][val_key] = user_val
        print("Start NPT...")
        masses, npt_pos, new_config = run_npt(
            data_out_path["npt_csv"], intge, pos, data_sim["data_freq"],
            data_sim["temperature_K"], data_sim["pressure_bar"],
            data_sim["friction_inv_ps"], data_sim["dt_ps"],
            data_sim["npt_steps"], config
        )
        print("Start NVT...")
        run_nvt(
            data_out_path["nvt_dcd"], data_out_path["npt_csv"],
            intge, npt_pos, masses, data_sim["data_freq"],
            data_sim["temperature_K"], data_sim["friction_inv_ps"],
            data_sim["dt_ps"], data_sim["nvt_steps"], new_config
        )
    elif args.command == "analyse":
        if args.rdf:
            print("calculate")
        if args.visco:
            print("calculate")
        if args.ion_cond_ne:
            print("calculate")
        if args.ion_cond_gk:
            print("calculate")
        if args.diffus:
            print("calculate")
        if args.trfnum_ne:
            print("calculate")
        if args.trfnum_gk:
            print("calculate")
        if args.msd:
            print("calculate")
        if args.haven:
            print("calculate")
    elif args.command == "plot":
        if args.rdf:
            print("plot")
        if args.visco:
            print("plot")
        if args.ion_cond_ne:
            print("plot")
        if args.ion_cond_gk:
            print("plot")
        if args.diffus:
            print("plot")
        if args.trfnum_ne:
            print("plot")
        if args.trfnum_gk:
            print("plot")
        if args.msd:
            print("plot")
        if args.haven:
            print("plot")


if __name__ == "__main__":
    main()
