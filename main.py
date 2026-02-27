
import yt_dlp
import argparse
import os
import sys
import re
import music_tag as tag
from pathlib import Path

DEFAULT_PATH = '~/Music/album' # default directory for yt-dlp 
	
def sanitize_format(fmt: str) -> str | None:
	
	match fmt:
		case 'flac' | 'm4a' | 'aac':
			return fmt
		case _:
			print(f'{sys.argv[0]}: invalid audio format \'{fmt}\'')
			return None

def main():
	
	argc = len(sys.argv)

	cli = argparse.ArgumentParser(description='music stealer', color=False)
	# arguments
	cli.add_argument('playlist_url', help='youtube playlist/album')
	cli.add_argument('-f', '--format', help='audio format to download', default='flac', type=sanitize_format, required=False)
	
	# yt-dlp options
	cli.add_argument('-l', '--loud', help='disable yt-dlp quiet option, which is enabled by default in this program', action='store_true', default=False)
	cli.add_argument('-v', '--verbose', help='enable yt-dlp verbose option', action='store_true', default=False)
	
	try:
		args = cli.parse_args()
		
		if args.format is None:
			return 1
	except argparse.ArgumentError as e:
		return print_usage(e)
		
	print(args.playlist_url)
	
	ydl_opts = {
		# 'format': f'best[ext={AUDIO_FORMAT}]',
		'format': f'{args.format}/bestaudio/best',
		'postprocessors': [{
			'key': 'FFmpegExtractAudio',
			'preferredcodec': f'{args.format}',
		}],
		'outtmpl': f'{DEFAULT_PATH}/%(playlist_index)02d-%(title)s.%(ext)s',
		'quiet': False | args.loud, # ??
		'verbose': args.verbose,
		'forcetitle': True,
	}
	
	yt_dlp.YoutubeDL(ydl_opts).download(args.playlist_url) # download playlist
	
	album_dir = Path('/Users/julian/Projects/freemusic/album/')
	print(str(album_dir))
	
	for f in album_dir.iterdir():
		file_name = str(f)
		if file_name.endswith(('.flac', '.aac', '.m4a')):	
			
			# format names
			# format_filename(file_name)
			
			fi = tag.load_file(file_name)
			fi['artist'] = 'Clairo'
			print(fi['artist'])
	
	return 0
	
if __name__ == '__main__':
	main()
	
	
def format_filename(file_name: str) -> str:
	
	out = re.sub(r"\s[([]Official\s(?:Video|Audio)[]\)]", "", file_name) 
	
def print_usage(e: argparse.ArgumentError) -> int:
	print(f'{e}\n{e.message}')
	return 1
