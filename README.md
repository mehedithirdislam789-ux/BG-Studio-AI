# BG Studio AI

Remove. Refine. Reimagine.

BG Studio AI is a Windows desktop background removal
application developed by Skill to Startup.

The application integrates an external AI-powered REST
API with a bilingual Aurora Glass desktop interface.

## Project Information

- Version: 1.0.0
- Publisher: Skill to Startup
- Platform: Windows 10 and Windows 11, 64-bit
- Languages: English and German
- License: MIT

## Features

- Drag-and-drop image importing
- AI-powered background removal
- Original and processed image previews
- Interactive comparison slider
- Transparent and solid backgrounds
- Custom background colours
- Background image replacement
- Undo and redo
- Sequential batch processing
- Persistent SQLite history
- PNG, JPG and WebP export
- Dark and light themes
- Secure API key storage
- Background processing workers

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| Desktop interface | PySide6 |
| HTTP client | Requests |
| AI provider | Cutout Labs |
| Image processing | Pillow |
| History database | SQLite |
| Credentials | Windows Credential Manager |
| Packaging | PyInstaller |
| Installer | Inno Setup |

## Architecture

The project separates presentation, backend services,
background workers, localization and persistent storage.

- app/services: API, image, export and history services
- app/workers: Background processing
- app/ui: Desktop interface
- app/localization: English and German translations
- scripts: Resource generation and packaging
- installer: Windows installation configuration
- docs: API learning documentation

## Development Installation

Python 3.12 is required.

Open PowerShell inside the project directory.

```powershell
py -3.12 -m venv .venv

.\.venv\Scripts\python.exe -m pip install -r requirements.txt

.\.venv\Scripts\python.exe main.py
```

The default application data directory is:

`D:\BG_Studio_AI_Data`

The D drive must be available.

## API Configuration

1. Visit the official Cutout Labs website.
2. Obtain your own API key.
3. Open BG Studio AI.
4. Navigate to Settings.
5. Enter and save your API key.
6. Select Verify Connection.

API credentials are stored using Windows Credential
Manager rather than source files or JSON configuration.

Official documentation:

https://www.cutoutlabs.com/docs

API quotas and service conditions may change.

## Usage

1. Import an image.
2. Select Remove Background.
3. Review the external processing privacy notice.
4. Wait for the processed image.
5. Customize the background locally.
6. Export the result.

## Privacy and Security

Images are uploaded to Cutout Labs only after an
explicit processing action.

The external provider's privacy policy and terms apply.

The application does not permanently copy original
images into its data directory.

History records contain processing metadata and
exported file locations.

Private API keys must never be committed to GitHub.

## Build

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build.ps1
```

Executable location:

`dist\BGStudioAI\BGStudioAI.exe`

Compile `installer\BGStudioAI.iss` using Inno Setup
to generate the Windows installation package.

## Screenshots

Screenshots will be added after local application
verification.

## Learning Objectives

- REST API integration
- HTTP GET and POST requests
- API authentication
- Multipart image uploads
- Binary and JSON responses
- Error handling
- Background workers
- Windows application deployment

## Limitations

- Internet access is required for background removal.
- Users must supply their own API key.
- API availability and output quality depend on the
  external provider.
- Cancellation cannot guarantee reversal of a request
  already submitted to the API.
- The application source requires local Windows and
  live API verification before release.

## License

The application source code is licensed under MIT.

External services and third-party dependencies are
subject to their respective licenses and terms.

Developed by Skill to Startup.