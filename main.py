
import yt_dlp
import argparse
import os
import sys
import re
import music_tag as tag
from pathlib import Path

DEFAULT_PATH = Path(f'{Path.home()}/Music/album') # default directory for yt-dlp 
	
def sanitize_format(fmt: str) -> str | None:
	
	match fmt:
		case 'flac' | 'm4a' | 'aac':
			return fmt
		case _:
			print(f'{sys.argv[0]}: invalid audio format \'{fmt}\'')
			return None
			
def format_filename(file_name: str, artist_name: str) -> str:
	
	out = re.sub(r"\s[([]Official\s(?:Video|Audio)[]\)]", "", file_name)
	out = re.sub(rf"{artist_name}[-\s]*", "", out)
	out = out.replace(' ', '-')
	out = re.sub(r'[;\',/:]()', "", out)
	out = out.lower()
	
	return out
	
def print_usage(e: argparse.ArgumentError) -> int:
	print(f'{e}\n{e.message}')
	return 1
	
def parse_track(track_name: str) -> (int, str):
	
	matches = re.search(r'^([0-9]{,3})-([a-zA-Z0-9].*)\.[a-zA-Z0-9].{3,4}$', track_name)
	
	return (matches.group(1), matches.group(2))
	

def main():
	
	argc = len(sys.argv)

	cli = argparse.ArgumentParser(description='music stealer', color=False)
	# arguments
	cli.add_argument('playlist_url', help='youtube playlist/album')
	cli.add_argument('-f', '--format', help='audio format to download (default flac)', default='flac', type=sanitize_format, required=False)
	cli.add_argument('-o', '--output-directory', help='change output directory (Default ~/Music/album)', default=DEFAULT_PATH, required=False) # TODO: sanitize input
	cli.add_argument('-a', '--artist-name', help='artist name, used for output file formatting and tagging')
	cli.add_argument('-A', '--album-name', help='album name, used for output file formatting and tagging')
	
	# yt-dlp options
	# cli.add_argument('-l', '--loud', help='disable yt-dlp quiet option, which is enabled by default in this program', action='store_true', default=False)
	cli.add_argument('-v', '--verbose', help='enable yt-dlp verbose option', action='store_true', default=False)
	
	try:
		args = cli.parse_args()
		
		if args.format is None:
			return 1 # TODO: this sucks
	except argparse.ArgumentError as e:
		return print_usage(e)
		
	print(args.playlist_url)
	
	ydl_opts = {
		'format': f'{args.format}/bestaudio/best',
		'postprocessors': [{
			'key': 'FFmpegExtractAudio',
			'preferredcodec': f'{args.format}',
		}],
		'outtmpl': f'{args.output_directory}/%(playlist_index)02d-%(title)s.%(ext)s',
		'quiet': False,
		'verbose': args.verbose,
	}
	
	# yt_dlp.YoutubeDL(ydl_opts).download(args.playlist_url) # download playlist
	
	print(f'output: {args.output_directory}')
	album_dir = Path(args.output_directory)
	print(str(album_dir))
	
	for f in album_dir.iterdir():
		file_path = str(f)
		if file_path.endswith(('.flac', '.aac', '.m4a')):	
			
			# set ID3 tag information (TODO: cover image; could use discogs api?)
			file = tag.load_file(file_path)
			(track_num, track_name) = parse_track(f.name)
			file['artist'] = args.artist_name
			file['album'] = args.album_name
			file['tracknumber'] = track_num
			file['tracktitle'] = track_name
			file.save()
			
			# format filenames
			file_name = f.name
			cleaned = format_filename(file_name, args.artist_name)
			new_file_path = file_path[:file_path.rindex('/') + 1]
			os.rename(file_path, new_file_path + cleaned)
	
	return 0
	
if __name__ == '__main__':
	main()
	