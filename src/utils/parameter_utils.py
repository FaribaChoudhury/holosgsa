from typing import Dict


class ParameterUtils:
    """Minimal parameter utilities."""

    @staticmethod
    def to_problem_dict(parameters: Dict[str, Dict]):
        names = list(parameters.keys())
        bounds = [[v["min"], v["max"]] for v in parameters.values()]
        return {"num_vars": len(names), "names": names, "bounds": bounds}


