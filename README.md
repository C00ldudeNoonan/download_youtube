# Download YouTube

A Python script to download YouTube videos with metadata (subtitles, descriptions, and info JSON).

## Installation

Install dependencies using `uv` (or your preferred package manager):

```bash
uv sync
```

## Usage

### Download a single video

```bash
python video_download.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Specify custom output directory

```bash
python video_download.py "https://www.youtube.com/watch?v=VIDEO_ID" --output custom_folder
```

or using the short form:

```bash
python video_download.py "https://www.youtube.com/watch?v=VIDEO_ID" -o custom_folder
```

### Process videos from CSV

```bash
python video_download.py --csv raw_data.csv
```

The CSV file should have a `video_url` column. The script will update the CSV with download status, titles, durations, and paths.

### Get help

```bash
python video_download.py --help
```

## Output

Each downloaded video is saved in its own folder with:
- Video file (MP4 format)
- Subtitles (VTT format, if available)
- Description file
- Info JSON file with metadata

## Requirements

- Python >= 3.11
- yt-dlp
- pandas (for CSV processing)

