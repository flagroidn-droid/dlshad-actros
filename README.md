# DLSHAD ACTROS

Offline Android application built with Python and Kivy.

## Features
- Kurdish interface
- Save and review vehicle symptom notes locally
- Search a starter set of generic OBD-II fault codes
- Clear local history
- Build an Android debug APK with GitHub Actions

## Build APK
1. Open the repository's **Actions** tab.
2. Select **Build DLSHAD ACTROS APK**.
3. Run the workflow or push to the configured branch.
4. When the run completes, download the **DLSHAD-ACTROS-APK** artifact.
5. Extract the ZIP and install the APK on Android.

## Limitations
This release is an offline starter utility. It does not connect to an Actros ECU, diagnostic adapter, Xentry, or an online AI service. The included OBD-II list is limited and is not a replacement for Mercedes-Benz model-specific diagnostic data or workshop procedures.
