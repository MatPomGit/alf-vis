# Pylint regression gate

The baseline records the 1,524 existing Pylint diagnostics from run [46155547553](https://github.com/MatPomGit/alf-vis/actions/runs/46155547553) at commit `83c1402e98fe445bc59d150cdf194d9ade8f945c`. The same diagnostic multiset was observed on Python 3.10, 3.11 and 3.12. This is technical debt, not a clean lint result.

Run `python -m pip install -e ".[dev]" pylint==4.1.4 astroid==4.3.4`, then `python tools/check_pylint.py` from the repository root. The full report remains visible. Any increase in the count of an existing diagnostic identity or any new identity fails CI; fatal diagnostics and unexpected tool failures also fail. The identity uses path, message ID and message, independent of line numbers. Identical messages in the same file are counted together, so replacing one occurrence with another may not be detected.

Reduce the baseline in the same PR when fixing existing findings; never increase it just to make CI pass. Optional hardware/demo dependencies are not installed in the base environment. The separate lib-ros pilot, Ruff, mypy, tests and Docker checks are unchanged.
