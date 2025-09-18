import os
from flask import Flask, request, jsonify, send_from_directory
import uuid
from moviepy import VideoFileClip, concatenate_videoclips

# Note: The static_folder is relative to where the script is run.
# When running from the repo root, this will be correct.
app = Flask(__name__, static_folder='../frontend', static_url_path='')

# Get the absolute path of the directory where the script is located
basedir = os.path.abspath(os.path.dirname(__file__))

# Configuration
UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
OUTPUT_FOLDER = os.path.join(basedir, 'processed')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER


def concatenate_videos(video_files, output_path):
    """
    Concatenates a list of video files into a single video file.
    """
    clips = [VideoFileClip(f) for f in video_files]
    final_clip = concatenate_videoclips(clips, method="compose")
    final_clip.write_videofile(output_path)
    for clip in clips:
        clip.close()


@app.route('/')
def serve_index():
    # Serves the index.html file from the frontend directory
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/download/<session_id>/<filename>')
def download_file(session_id, filename):
    """
    Serves the processed file for download.
    """
    directory = os.path.join(app.config['OUTPUT_FOLDER'], session_id)
    return send_from_directory(directory, filename, as_attachment=True)


@app.route('/upload', methods=['POST'])
def upload_files():
    if 'files' not in request.files:
        return jsonify({'error': 'No files part in the request'}), 400

    files = request.files.getlist('files')

    if not files or all(f.filename == '' for f in files):
        return jsonify({'error': 'No selected files'}), 400

    session_id = str(uuid.uuid4())
    session_dir = os.path.join(app.config['UPLOAD_FOLDER'], session_id)
    os.makedirs(session_dir)

    video_files = []
    for file in files:
        if file and file.filename.lower().endswith(('.mp4', '.mov', '.avi')):
            filename = file.filename
            save_path = os.path.join(session_dir, filename)
            file.save(save_path)
            video_files.append(save_path)

    if not video_files:
        return jsonify({'error': 'No valid video files uploaded'}), 400

    output_filename = f"concatenated_{session_id}.mp4"
    output_session_dir = os.path.join(app.config['OUTPUT_FOLDER'], session_id)
    os.makedirs(output_session_dir)
    output_path = os.path.join(output_session_dir, output_filename)

    try:
        concatenate_videos(video_files, output_path)
    except Exception as e:
        return jsonify({'error': f'Failed to process videos: {str(e)}'}), 500

    download_url = f"/download/{session_id}/{output_filename}"

    return jsonify({
        'message': 'Files processed successfully',
        'download_url': download_url
    }), 200


if __name__ == '__main__':
    # Ensure the main upload and output folders exist
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    if not os.path.exists(app.config['OUTPUT_FOLDER']):
        os.makedirs(app.config['OUTPUT_FOLDER'])
    app.run(host='0.0.0.0', port=5000, debug=True)
