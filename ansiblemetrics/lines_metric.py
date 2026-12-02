from __future__ import annotations

from typing import Any

import yaml


class LinesMetric:
    """This is an abstract class the concrete classes measuring lines of code will extend."""

    def __init__(self, script: str) -> None:
        """The class constructor.

        Parameters
        ----------
        script : str
            A plain Ansible file

        """

        if script is None:
            raise TypeError("Parameter 'script' meant to be a string, not None.")

        try:
            # Check if is a valid yaml
            parsed = yaml.safe_load(script)
            if parsed is None:
                raise TypeError("Expected a not empty Ansible script")

            self.__yml: str = script

        except yaml.YAMLError:
            raise TypeError("Expected a valid Ansible script")

    @property
    def yml(self) -> str:
        """The plain Ansible file"""
        return self.__yml

    def count(self) -> Any:
        """Method to execute the metric.

        Example
        -------
        .. highlight:: python
        .. code-block:: python

            from ansiblemetrics.lines_metric import LinesMetric
            LinesMetric().count()
        """
