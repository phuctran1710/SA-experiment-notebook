"""Exceptions named in design/04_class_diagram.puml."""


class CycleDetectedError(Exception):
    pass


class NodeNotFoundError(Exception):
    pass


class ProjectNotFoundError(Exception):
    pass


class ProjectAlreadyExistsError(Exception):
    pass


class InvalidNodeFileError(Exception):
    pass


class ParametersLockedError(Exception):
    pass


class InvalidExperimentInputError(Exception):
    pass


class NoOpenProjectError(Exception):
    pass


class UnresolvedMergeConflictError(Exception):
    def __init__(self, unresolved_keys: list[str]):
        super().__init__(f"Unresolved merge conflicts: {', '.join(unresolved_keys)}")
        self.unresolved_keys = list(unresolved_keys)


class IneligibleMergeParentError(Exception):
    def __init__(self, parent_ids: list[str]):
        super().__init__(f"Ineligible merge parents: {', '.join(parent_ids)}")
        self.parent_ids = list(parent_ids)


class MultipleRootsError(Exception):
    def __init__(self, root_ids: list[str]):
        super().__init__("A project can have only one root. Roots found: " + ", ".join(root_ids))
        self.root_ids = list(root_ids)


class StaleMergePreviewError(Exception):
    pass


class InvalidStateTransitionError(Exception):
    pass


class MissingMetricError(Exception):
    pass


class InvalidMetricError(Exception):
    pass


class InvalidSearchCriteriaError(Exception):
    pass
