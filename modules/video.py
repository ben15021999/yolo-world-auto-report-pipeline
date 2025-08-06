from moviepy import VideoFileClip


def extract_frames_between(video_path, start_time, end_time, fps=1):
    clip = VideoFileClip(video_path).subclipped(start_time, end_time)
    return list(clip.iter_frames(fps=fps))
