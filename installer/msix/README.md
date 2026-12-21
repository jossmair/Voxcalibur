# Voxcalibur MSIX StartupTask

This creates no Run-key entry in packaged mode. With the new Voxcalibur executable already staged beside the existing AppxManifest.xml, run from **x64 Visual Studio Developer PowerShell (PowerShell 7)**:

    pwsh -File installer/msix/stage-startup.ps1 -PackageRoot <unsigned-package-folder>

Then pack with the SDK's MakeAppx. Do not assign a new product identity or Application Id. The manifest is modified only on the staging copy. The compiled helper is an MSIX-only sibling of Voxcalibur.exe, not a component of the portable or classic installation packages. It starts Voxcalibur --minimized on sign-in, and manages the native StartupTask from the UI through a bounded, asynchronous process.

Validate using a disposable Windows user/VM and a test-signed package. First manual launch should register the opt-in task (off by default). Turn the option on in Voxcalibur, verify Windows Settings reflects it, sign out and back in, and verify only one instance starts without displaying the main window. Turn it off through Windows Settings and return focus to the app; the toggle must be off and direct users back to Settings when the OS disallows re-enabling from the app. Repeat sign-out/in after disabling, then verify upgrade/uninstall and classic installer/portable behavior independently. Keep the public Store submission gated on this check.
