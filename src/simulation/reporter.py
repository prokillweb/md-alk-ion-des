import tqdm.auto as tqdm
from openmm.app import Simulation, StateDataReporter
from openmm import State


class TqdmReporterNPT(StateDataReporter):
    """The progress bar integrated with the NPT run"""
    def __init__(
        self, csv_path: str, report_int: int, npt_steps: int, **kwargs
    ):
        super().__init__(csv_path, report_int, **kwargs)
        self._pbar = tqdm.tqdm(
            total=npt_steps, desc="NPT Progress", unit="steps",
            mininterval=5.0, maxinterval=60.0
        )
        self._last_step = 0

    def report(self, simulation: Simulation, state: State):
        current_step = simulation.currentStep
        self._pbar.update(current_step - self._last_step)
        self._last_step = current_step
        super().report(simulation, state)
        if current_step >= self._pbar.total:
            self._pbar.close()

    def __del__(self):
        if hasattr(self, '_pbar'):
            self._pbar.close()
