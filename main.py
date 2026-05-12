from argparse import ArgumentParser
import json
import sys
from src_code.utils.quick_retr import quick_init_pack, retr_sim_and_out_data
from src_code.simulation.system_setup import initialise_system
from src_code.simulation.min_equil import run_npt, run_nvt


def main():
    parser = ArgumentParser(
        description="The unified interface for running the programme."
    )
    all_des = ["dma", "dmpu", "fnma", "tmu"]
    data_args = [
        ("--npt_steps", int, "npt_steps", "The number of steps for NPT."),
        ("--nvt_steps", int, "nvt_steps", "The number of steps for NVT."),
        ("--temp", float, "temperature_K", "The temperature in Kelvins."),
        ("--pres", float, "pressure_bar", "The pressure in bars."),
        ("--fric", float, "friction_inv_ps", "The friction coeff in inv ps."),
        ("--dt", float, "dt_ps", "The timestep in ps."),
        ("--data_freq", int, "data_freq", "The frequency of recording data.")
    ]
    for des in all_des:
        parser.add_argument(
            f"--{des}_count", type=int,
            help=f"Number of {des.upper()} molecules"
        )
    parser.add_argument(
        "--config", type=str, required=True,
        help="The path to the config file (required).",
    )
    for flag, arg_type, key, help_text in data_args:
        parser.add_argument(
            flag, type=arg_type, help=help_text
        )
    args = parser.parse_args()
    try:
        with open(args.config, "r") as f:
            config_data = json.load(f)
    except FileNotFoundError:
        print(f"CRITICAL ERROR: Config file {args.config} not found")
        sys.exit(1)
    sys_name = config_data["system_name"]
    active_des = next((d for d in all_des if d in sys_name), None)
    if not active_des:
        print(f"CRITICAL ERROR: System name {sys_name} does not match any DES")
        sys.exit(1)
    for des in all_des:
        user_val = getattr(args, f"{des}_count")
        if user_val is not None and des != active_des:
            print(
                f"CRITICAL ERROR: This is a {active_des}, can not use --{des}!"
            )
            sys.exit(1)
    user_mol_number = getattr(args, f"{active_des}_count")
    if user_mol_number is not None:
        for mol in config_data["molecules"]:
            if mol["mol_name"] == active_des:
                mol["number"] = user_mol_number
    for flag, arg_type, key, help_text in data_args:
        attr_name = flag.lstrip("-")
        user_val = getattr(args, attr_name)
        if user_val is None:
            setattr(args, attr_name, config_data["simulation"][key])
        else:
            config_data["simulation"][key] = user_val
    print("Creating molecules...")
    config = quick_init_pack(args.config)
    print("Initialisation...")
    pos, intge = initialise_system(
        config,
        force_field="openff-2.3.0.offxml"
    )
    print("Retrieve the data...")
    data_sim, data_out_path = retr_sim_and_out_data(config)
    print("Start NPT...")
    masses, npt_pos, dma_dry_config = run_npt(
        data_out_path["npt_csv"], intge, pos, data_sim["data_freq"],
        data_sim["temperature_K"], data_sim["pressure_bar"],
        data_sim["friction_inv_ps"], data_sim["dt_ps"], data_sim["npt_steps"],
        config
    )
    print("Start NVT...")
    run_nvt(
        data_out_path["nvt_dcd"], data_out_path["npt_csv"],
        intge, npt_pos, masses, data_sim["data_freq"],
        data_sim["temperature_K"], data_sim["friction_inv_ps"],
        data_sim["dt_ps"], data_sim["nvt_steps"], dma_dry_config
    )


if __name__ == "__main__":
    main()
