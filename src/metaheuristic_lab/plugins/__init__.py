# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-PLUGIN-PACKAGE-V020-0001

"""Plugin discovery and local enable/disable policy for MORP."""

from metaheuristic_lab.plugins.manager import PluginManager, is_plugin_enabled

__all__ = ["PluginManager", "is_plugin_enabled"]
