from yt_dlp import YoutubeDL
import os
import pandas as pd
from datetime import datetime
import argparse
import sys

def clean_title(title):
    # Replace spaces with underscores and remove any invalid filename characters
    return title.replace(' ', '_').replace('/', '_').replace('\\', '_')


def download_video(url, base_output_path="raw_videos"):
    """Download a video and return its metadata"""
    try:
        # First, get the video info without downloading
        with YoutubeDL() as ydl:
            info = ydl.extract_info(url, download=False)
            
        title = clean_title(info['title'])
        duration = info.get('duration', 0)  # Duration in seconds
        
        # Create a folder for this video
        video_folder = os.path.join(base_output_path, title)
        os.makedirs(video_folder, exist_ok=True)

        # Configure the download options
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',  # Prefer MP4
            'outtmpl': os.path.join(video_folder, '%(title)s.%(ext)s'),
            'restrictfilenames': True,
            'writesubtitles': True,
            'writedescription': True,
            'writeinfojson': True,
            'quiet': False,
            'progress': True,
            'merge_output_format': 'mp4'  # Ensure final format is MP4
        }

        # Download the video
        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            
        return {
            'success': True,
            'title': info['title'],
            'folder_path': video_folder,
            'duration': duration,
            'error': None
        }
        
    except Exception as e:
        print(f"Download error: {str(e)}")
        return {
            'success': False,
            'title': None,
            'folder_path': None,
            'duration': None,
            'error': str(e)
        }

def process_csv(csv_path, base_output_path="raw_videos"):
    """Process all videos from CSV and update with results"""
    print(f"Starting to process videos from {csv_path}")
    
    try:
        # Read the CSV file
        df = pd.read_csv(csv_path)
        
        # Ensure required columns exist
        if 'video_url' not in df.columns:
            print("Error: CSV must contain a 'video_url' column")
            return
            
        # Add columns if they don't exist
        if 'downloaded' not in df.columns:
            df['downloaded'] = False
        if 'video_title' not in df.columns:
            df['video_title'] = None
        if 'video_length' not in df.columns:
            df['video_length'] = None
        if 'folder_path' not in df.columns:
            df['folder_path'] = None
        if 'download_date' not in df.columns:
            df['download_date'] = None
        if 'error_message' not in df.columns:
            df['error_message'] = None
            
        # Process each video
        for index, row in df.iterrows():
            # Skip if already downloaded successfully
            if pd.notna(row['downloaded']) and row['downloaded'] == True:
                print(f"Skipping already downloaded video: {row['video_url']}")
                continue
                
            print(f"\nProcessing video {index + 1}/{len(df)}: {row['video_url']}")
            
            # Download video and get metadata
            result = download_video(row['video_url'], base_output_path)
            # Update DataFrame with results
            df.loc[index, 'downloaded'] = result['success']
            df.loc[index, 'video_title'] = result['title']
            df.loc[index, 'video_length'] = result['duration']
            df.loc[index, 'folder_path'] = result['folder_path']
            df.loc[index, 'error_message'] = result['error']
            df.loc[index, 'download_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Save after each video in case of interruption
            df.to_csv(csv_path, index=False)
            
            if result['success']:
                print(f"Successfully downloaded: {result['title']}")
            else:
                print(f"Failed to download. Error: {result['error']}")
        
        print("\nProcessing complete! Check the updated CSV file for results.")
        
    except Exception as e:
        print(f"An error occurred while processing the CSV: {str(e)}")

def main():
    parser = argparse.ArgumentParser(
        description="Download YouTube videos with metadata",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s https://www.youtube.com/watch?v=VIDEO_ID
  %(prog)s https://www.youtube.com/watch?v=VIDEO_ID --output custom_folder
  %(prog)s --csv raw_data.csv
  %(prog)s --csv raw_data.csv --output custom_folder
        """
    )
    
    parser.add_argument(
        'url',
        nargs='?',
        help='YouTube video URL to download'
    )
    
    parser.add_argument(
        '--csv',
        metavar='PATH',
        help='Process videos from CSV file (must contain a "video_url" column)'
    )
    
    parser.add_argument(
        '--output', '-o',
        default='raw_videos',
        help='Output directory for downloaded videos (default: raw_videos)'
    )
    
    args = parser.parse_args()
    
    # Validate that either URL or CSV is provided
    if not args.csv and not args.url:
        parser.error("Either a URL or --csv option must be provided")
    
    if args.csv and args.url:
        parser.error("Cannot specify both URL and --csv option. Use one or the other.")
    
    # Create base output directory if it doesn't exist
    os.makedirs(args.output, exist_ok=True)
    
    # If CSV mode is specified, process CSV
    if args.csv:
        if not os.path.exists(args.csv):
            print(f"Error: CSV file '{args.csv}' not found")
            sys.exit(1)
        process_csv(args.csv, args.output)
    # If URL is provided, download single video
    else:
        print(f"Downloading video from: {args.url}")
        result = download_video(args.url, args.output)
        
        if result['success']:
            print(f"\n✓ Successfully downloaded: {result['title']}")
            print(f"  Duration: {result['duration']} seconds")
            print(f"  Saved to: {result['folder_path']}")
            sys.exit(0)
        else:
            print(f"\n✗ Failed to download video")
            print(f"  Error: {result['error']}")
            sys.exit(1)

if __name__ == "__main__":
    main()