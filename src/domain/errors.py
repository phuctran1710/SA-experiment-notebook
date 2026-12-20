"""Domain errors surfaced by the notebook interface."""


class CycleDetectedError(ValueError):
    pass


class NodeNotFoundError(ValueError):
    pass


class ProjectNotFoundError(ValueError):
    pass


class ProjectAlreadyExistsError(ValueError):
    pass


class InvalidNodeFileError(ValueError):
    pass


class ParametersLockedError(ValueError):
    pass


class InvalidExperimentInputError(ValueError):
    pass


class NoOpenProjectError(ValueError):
    pass


class UnresolvedMergeConflictError(ValueError):
    def __init__(self, unresolved_keys: list[str]) -> None:
        self.unresolved_keys = unresolved_keys
        super().__init__("Choose a parent value for " + ", ".join(unresolved_keys) + ".")


class IneligibleMergeParentError(ValueError):
    def __init__(self, parent_ids: list[str]) -> None:
        self.parent_ids = parent_ids
        super().__init__("Merge parents must be COMPLETED: " + ", ".join(parent_ids) + ".")


class StaleMergePreviewError(ValueError):
    pass


class InvalidStateTransitionError(ValueError):
    pass


class MissingMetricError(ValueError):
    pass


class InvalidMetricError(ValueError):
    pass


class InvalidSearchCriteriaError(ValueError):
    pass
