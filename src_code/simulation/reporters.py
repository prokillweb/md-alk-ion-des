"""This file contains custom OpenMM reporters that integrate
tqdm progress bars for both NPT and NVT simulations."""
import tqdm
from openmm.app import DCDReporter, Simulation, StateDataReporter
from openmm import State


class TqdmReporterNPT(StateDataReporter):
    """The progress bar integrated with the NPT run"""
    def __init__(
        self, csv_path: str, report_int: int, npt_steps: int, **kwargs
    ):
        super().__init__(csv_path, report_int, **kwargs)
        self._pbar = tqdm.tqdm(total=npt_steps, desc="NPT Progress",
                               unit="steps")
        self._last_step = 0

    def report(self, simulation: Simulation, state: State):
        current_step = simulation.currentStep
        self._pbar.update(current_step - self._last_step)
        self._last_step = current_step
        super().report(simulation, state)

    def __del__(self):
        if hasattr(self, '_pbar'):
            self._pbar.close()


class TqdmReporterNVT(DCDReporter):
    """The progress bar integrated with the NVT run"""
    def __init__(self, dcd_path: str, report_int: int, nvt_steps: int):
        super().__init__(dcd_path, report_int)
        self._pbar = tqdm.tqdm(total=nvt_steps, desc="NVT Progress",
                               unit="steps")
        self._last_step = 0

    def report(self, simulation: Simulation, state: State):
        current_step = simulation.currentStep
        self._pbar.update(current_step - self._last_step)
        self._last_step = current_step
        super().report(simulation, state)

    def __del__(self):
        if hasattr(self, "_pbar"):
            self._pbar.close()
