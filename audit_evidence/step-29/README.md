# Step 29 Evidence — Production Desktop Installer & Offline-First Runtime

- **NSIS Installer:** `dist_rc/desktop-win/Creator Engine-v1.1.0-RC.3-win-x64.exe` (`103,805,968` bytes, SHA-256 `c115b4064fbe26fe57a496fc3c3e5529e0d6271ff383c0f4610edeb5a06ab531`)
- **Unpacked Executable:** `dist_rc/desktop-win/win-unpacked/Creator Engine.exe` (`213,947,904` bytes, SHA-256 `176af95b1247d3b7af842cec274f22e71f6f52eb376c27727a84cfdef441892c`)
- **Packaged Launch & Restart Smoke:** `CREATOR_DESKTOP_SMOKE_EXIT=1` run 1 & run 2 exited `0`; `creator_desktop.db` created in isolated `userData`; `_quarantine/` absent from packaged resources.
