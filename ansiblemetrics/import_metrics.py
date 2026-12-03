"""Registry mapping metric identifiers to their metric classes."""

from __future__ import annotations

from typing import Any

# General metrics
from ansiblemetrics.general.lines_blank import LinesBlank
from ansiblemetrics.general.lines_code import LinesCode
from ansiblemetrics.general.lines_comment import LinesComment
from ansiblemetrics.general.num_conditions import NumConditions
from ansiblemetrics.general.num_decisions import NumDecisions
from ansiblemetrics.general.num_deprecated_keywords import NumDeprecatedKeywords
from ansiblemetrics.general.num_keys import NumKeys
from ansiblemetrics.general.num_math_operations import NumMathOperations
from ansiblemetrics.general.num_suspicious_comments import NumSuspiciousComments
from ansiblemetrics.general.num_tokens import NumTokens
from ansiblemetrics.general.text_entropy import TextEntropy

# Playbook scope
from ansiblemetrics.playbook.avg_play_size import AvgPlaySize
from ansiblemetrics.playbook.avg_task_size import AvgTaskSize
from ansiblemetrics.playbook.num_authorized_key import NumAuthorizedKey
from ansiblemetrics.playbook.num_become import NumBecome
from ansiblemetrics.playbook.num_blocks import NumBlocks
from ansiblemetrics.playbook.num_blocks_error_handling import NumBlocksErrorHandling
from ansiblemetrics.playbook.num_changed_when_failed_when import (
    NumChangedWhenFailedWhen,
)
from ansiblemetrics.playbook.num_commands import NumCommands
from ansiblemetrics.playbook.num_deprecated_modules import NumDeprecatedModules
from ansiblemetrics.playbook.num_distinct_modules import NumDistinctModules
from ansiblemetrics.playbook.num_external_modules import NumExternalModules
from ansiblemetrics.playbook.num_fact_modules import NumFactModules
from ansiblemetrics.playbook.num_file_exists import NumFileExists
from ansiblemetrics.playbook.num_file_mode import NumFileMode
from ansiblemetrics.playbook.num_file_modules import NumFileModules
from ansiblemetrics.playbook.num_filters import NumFilters
from ansiblemetrics.playbook.num_ignore_errors import NumIgnoreErrors
from ansiblemetrics.playbook.num_imported_playbooks import NumImportedPlaybooks
from ansiblemetrics.playbook.num_imported_roles import NumImportedRoles
from ansiblemetrics.playbook.num_imported_tasks import NumImportedTasks
from ansiblemetrics.playbook.num_included_roles import NumIncludedRoles
from ansiblemetrics.playbook.num_included_tasks import NumIncludedTasks
from ansiblemetrics.playbook.num_included_vars import NumIncludedVars
from ansiblemetrics.playbook.num_lookups import NumLookups
from ansiblemetrics.playbook.num_loops import NumLoops
from ansiblemetrics.playbook.num_name_with_vars import NumNameWithVars
from ansiblemetrics.playbook.num_no_log import NumNoLog
from ansiblemetrics.playbook.num_non_fqcn_modules import NumNonFqcnModules
from ansiblemetrics.playbook.num_parameters import NumParameters
from ansiblemetrics.playbook.num_paths import NumPaths
from ansiblemetrics.playbook.num_plays import NumPlays
from ansiblemetrics.playbook.num_prompts import NumPrompts
from ansiblemetrics.playbook.num_regex import NumRegex
from ansiblemetrics.playbook.num_roles import NumRoles
from ansiblemetrics.playbook.num_tasks import NumTasks
from ansiblemetrics.playbook.num_unique_names import NumUniqueNames
from ansiblemetrics.playbook.num_uri import NumUri
from ansiblemetrics.playbook.num_vars import NumVars
from ansiblemetrics.playbook.readability_score import ReadabilityScore

# Compliance metrics (Category 1 and 2)
from ansiblemetrics.compliance.num_bare_include import NumBareInclude
from ansiblemetrics.compliance.num_blanket_ignore_errors import NumBlanketIgnoreErrors
from ansiblemetrics.compliance.num_business_logic_in_playbooks import (
    NumBusinessLogicInPlaybooks,
)
from ansiblemetrics.compliance.num_injected_fact_access import NumInjectedFactAccess
from ansiblemetrics.compliance.num_inline_service_restarts import (
    NumInlineServiceRestarts,
)
from ansiblemetrics.compliance.num_state_latest import NumStateLatest
from ansiblemetrics.compliance.num_sudo_keywords import NumSudoKeywords
from ansiblemetrics.compliance.num_unquoted_modes import NumUnquotedModes

__all__ = ["general_metrics", "playbook_metrics", "compliance_metrics"]

general_metrics: dict[str, type[Any]] = {
    "lines_code": LinesCode,
    "lines_blank": LinesBlank,
    "lines_comment": LinesComment,
    "num_conditions": NumConditions,
    "num_decisions": NumDecisions,
    "num_deprecated_keywords": NumDeprecatedKeywords,
    "num_keys": NumKeys,
    "num_math_operations": NumMathOperations,
    "num_suspicious_comments": NumSuspiciousComments,
    "num_tokens": NumTokens,
    "text_entropy": TextEntropy,
}

playbook_metrics: dict[str, type[Any]] = {
    "avg_play_size": AvgPlaySize,
    "avg_task_size": AvgTaskSize,
    "num_authorized_key": NumAuthorizedKey,
    "num_become": NumBecome,
    "num_blocks": NumBlocks,
    "num_block_error_handling": NumBlocksErrorHandling,
    "num_changed_when_failed_when": NumChangedWhenFailedWhen,
    "num_commands": NumCommands,
    "num_deprecated_modules": NumDeprecatedModules,
    "num_distinct_modules": NumDistinctModules,
    "num_external_modules": NumExternalModules,
    "num_fact_modules": NumFactModules,
    "num_file_exists": NumFileExists,
    "num_file_mode": NumFileMode,
    "num_file_modules": NumFileModules,
    "num_filters": NumFilters,
    "num_ignore_errors": NumIgnoreErrors,
    "num_import_playbook": NumImportedPlaybooks,
    "num_import_role": NumImportedRoles,
    "num_import_tasks": NumImportedTasks,
    "num_include_role": NumIncludedRoles,
    "num_include_tasks": NumIncludedTasks,
    "num_include_vars": NumIncludedVars,
    "num_lookups": NumLookups,
    "num_loops": NumLoops,
    "num_names_with_vars": NumNameWithVars,
    "num_no_log": NumNoLog,
    "num_non_fqcn_modules": NumNonFqcnModules,
    "num_parameters": NumParameters,
    "num_paths": NumPaths,
    "num_plays": NumPlays,
    "num_prompts": NumPrompts,
    "num_regex": NumRegex,
    "num_roles": NumRoles,
    "num_tasks": NumTasks,
    "num_unique_names": NumUniqueNames,
    "num_uri": NumUri,
    "num_vars": NumVars,
    "readability_score": ReadabilityScore,
}

# Compliance metrics (Category 1: Deprecation + Category 2: Best Practices)
compliance_metrics: dict[str, type[Any]] = {
    # Category 1: Deprecation Compliance (Critical for ansible-core 2.24)
    "num_injected_fact_access": NumInjectedFactAccess,
    "num_bare_include": NumBareInclude,
    "num_sudo_keywords": NumSudoKeywords,
    "num_state_latest": NumStateLatest,
    # Category 2: Current Best Practices (HIGH)
    "num_unquoted_modes": NumUnquotedModes,
    "num_inline_service_restarts": NumInlineServiceRestarts,
    "num_business_logic_in_playbooks": NumBusinessLogicInPlaybooks,
    "num_blanket_ignore_errors": NumBlanketIgnoreErrors,
}
