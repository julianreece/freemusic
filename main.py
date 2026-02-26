
import yt_dlp
import argparse
import os
import sys 

AUDIO_FORMAT 	= 'flac'
AUDIO_QUALITY 	= 3

# temp
URL = ['https://www.youtube.com/watch?v=J1pgIW-xLHo&list=OLAK5uy_l21qE6lFgEfr5LkNCC2vYkIW-vb-8spT0']

def main():
	
	argc = len(sys.argv)
	
	ydl_opts = {
		# 'format': f'best[ext={AUDIO_FORMAT}]',
		'format': 'aac/bestaudio/best',
		'postprocessors': [{
			'key': 'FFmpegExtractAudio',
			'preferredcodec': 'aac',
		}],
		'output': '~/Projects/freemusic/album/%(playlist_index)02d-%(title)s.%(ext)s'
	}
	
	yt_dlp.YoutubeDL(ydl_opts).download(URL)
	
	return 0
	
if __name__ == '__main__':
	main()