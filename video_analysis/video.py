import cv2
import numpy as np
import json
from datetime import datetime
from pathlib import Path

class TennisBallAnalyzer:
    def __init__(self, video_path, output_dir="analysis_results"):
        """
        Initialize the tennis ball analyzer.
        
        Args:
            video_path: Path to the video file
            output_dir: Directory to save analysis results
        """
        self.video_path = video_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Ball detection parameters (HSV color space for yellow-green tennis ball)
        self.lower_yellow = np.array([20, 100, 100])
        self.upper_yellow = np.array([40, 255, 255])
        
        # Tracking parameters
        self.min_ball_radius = 5
        self.max_ball_radius = 50
        self.position_history = []
        self.shot_times = []
        self.fps = None
        
    def detect_ball(self, frame):
        """
        Detect tennis ball in a frame using color detection and Hough circles.
        
        Returns:
            Tuple of (x, y, radius) or None if no ball detected
        """
        # Convert to HSV color space
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Create mask for yellow-green colors
        mask = cv2.inRange(hsv, self.lower_yellow, self.upper_yellow)
        
        # Apply morphological operations to reduce noise
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        # Detect circles using Hough transform
        circles = cv2.HoughCircles(
            mask,
            cv2.HOUGH_GRADIENT,
            dp=1,
            minDist=50,
            param1=50,
            param2=15,
            minRadius=self.min_ball_radius,
            maxRadius=self.max_ball_radius
        )
        
        if circles is not None:
            circles = np.uint16(np.around(circles))
            # Return the first detected circle
            x, y, r = circles[0][0]
            return (int(x), int(y), int(r))
        
        return None
    
    def detect_direction_change(self, positions, window=10):
        """
        Detect when the ball changes direction (indicating a shot).
        
        Args:
            positions: List of (x, y, timestamp) tuples
            window: Number of frames to consider for direction calculation
        
        Returns:
            List of timestamps where direction changes occurred
        """
        if len(positions) < window * 2:
            return []
        
        direction_changes = []
        
        for i in range(window, len(positions) - window):
            # Calculate velocity before and after current position
            before_positions = positions[i-window:i]
            after_positions = positions[i:i+window]
            
            # Calculate average velocity vectors
            if before_positions and after_positions:
                dx_before = np.mean([before_positions[j+1][0] - before_positions[j][0] 
                                    for j in range(len(before_positions)-1)])
                dy_before = np.mean([before_positions[j+1][1] - before_positions[j][1] 
                                    for j in range(len(before_positions)-1)])
                
                dx_after = np.mean([after_positions[j+1][0] - after_positions[j][0] 
                                   for j in range(len(after_positions)-1)])
                dy_after = np.mean([after_positions[j+1][1] - after_positions[j][1] 
                                   for j in range(len(after_positions)-1)])
                
                # Check if horizontal direction reversed (primary indicator)
                if dx_before * dx_after < 0 and abs(dx_before) > 2 and abs(dx_after) > 2:
                    direction_changes.append(positions[i][2])
        
        return direction_changes
    
    def analyze_video(self, visualize=True):
        """
        Analyze the video and calculate shot timing statistics.
        
        Args:
            visualize: Whether to create an output video with annotations
        
        Returns:
            Dictionary containing analysis results
        """
        cap = cv2.VideoCapture(self.video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {self.video_path}")
        
        self.fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        print(f"Video: {width}x{height} @ {self.fps} fps, {total_frames} frames")
        
        # Setup video writer if visualizing
        output_path = None
        if visualize:
            output_path = self.output_dir / f"analyzed_{Path(self.video_path).name}"
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(str(output_path), fourcc, self.fps, (width, height))
        
        frame_count = 0
        self.position_history = []
        
        print("Processing video...")
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            timestamp = frame_count / self.fps
            ball_pos = self.detect_ball(frame)
            
            if ball_pos is not None:
                x, y, r = ball_pos
                self.position_history.append((x, y, timestamp))
                
                if visualize:
                    # Draw circle around detected ball
                    cv2.circle(frame, (x, y), r, (0, 255, 0), 2)
                    cv2.circle(frame, (x, y), 2, (0, 0, 255), 3)
            
            if visualize:
                # Add frame info
                cv2.putText(frame, f"Frame: {frame_count}/{total_frames}", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                out.write(frame)
            
            frame_count += 1
            if frame_count % 100 == 0:
                print(f"Processed {frame_count}/{total_frames} frames...")
        
        cap.release()
        if visualize:
            out.release()
            print(f"Annotated video saved to: {output_path}")
        
        # Detect shots (direction changes)
        print("\nAnalyzing shot timing...")
        shot_timestamps = self.detect_direction_change(self.position_history)
        
        # Calculate time between shots (rally pacing)
        rally_times = []
        for i in range(len(shot_timestamps) - 1):
            time_diff = shot_timestamps[i + 1] - shot_timestamps[i]
            rally_times.append(time_diff)
        
        # Generate statistics
        results = self._generate_statistics(rally_times, shot_timestamps)
        
        # Save results
        self._save_results(results)
        
        return results
    
    def _generate_statistics(self, rally_times, shot_timestamps):
        """Generate statistical analysis of shot timing."""
        if not rally_times:
            return {
                "error": "No shots detected in video",
                "detection_count": len(self.position_history)
            }
        
        results = {
            "video_path": str(self.video_path),
            "analysis_date": datetime.now().isoformat(),
            "fps": self.fps,
            "total_shots_detected": len(shot_timestamps),
            "shot_timestamps": shot_timestamps,
            "rally_times_seconds": rally_times,
            "statistics": {
                "mean_time_between_shots": float(np.mean(rally_times)),
                "median_time_between_shots": float(np.median(rally_times)),
                "std_dev": float(np.std(rally_times)),
                "min_time": float(np.min(rally_times)),
                "max_time": float(np.max(rally_times)),
                "total_rally_time": float(np.sum(rally_times))
            }
        }
        
        return results
    
    def _save_results(self, results):
        """Save analysis results to JSON file."""
        output_file = self.output_dir / f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\nResults saved to: {output_file}")
    
    def print_summary(self, results):
        """Print a formatted summary of the analysis."""
        if "error" in results:
            print(f"\nError: {results['error']}")
            print(f"Ball positions detected: {results.get('detection_count', 0)}")
            return
        
        stats = results["statistics"]
        print("\n" + "="*60)
        print("TENNIS SHOT PACING ANALYSIS")
        print("="*60)
        print(f"\nVideo: {Path(results['video_path']).name}")
        print(f"Total shots detected: {results['total_shots_detected']}")
        print(f"\nShot Pacing Statistics:")
        print(f"  Mean time between shots: {stats['mean_time_between_shots']:.3f} seconds")
        print(f"  Median time: {stats['median_time_between_shots']:.3f} seconds")
        print(f"  Std deviation: {stats['std_dev']:.3f} seconds")
        print(f"  Fastest shot: {stats['min_time']:.3f} seconds")
        print(f"  Slowest shot: {stats['max_time']:.3f} seconds")
        print(f"  Total rally time: {stats['total_rally_time']:.2f} seconds")
        print("="*60)


def compare_videos(video_paths, labels=None):
    """
    Compare shot pacing across multiple videos (e.g., amateur vs professional).
    
    Args:
        video_paths: List of video file paths
        labels: Optional list of labels for each video (e.g., ["Amateur", "Professional"])
    """
    if labels is None:
        labels = [f"Video {i+1}" for i in range(len(video_paths))]
    
    results = []
    
    for video_path, label in zip(video_paths, labels):
        print(f"\n\nAnalyzing {label}...")
        print("-" * 60)
        analyzer = TennisBallAnalyzer(video_path)
        result = analyzer.analyze_video(visualize=True)
        result["label"] = label
        results.append(result)
        analyzer.print_summary(result)
    
    # Comparison summary
    print("\n\n" + "="*60)
    print("COMPARISON SUMMARY")
    print("="*60)
    
    for result in results:
        if "error" not in result:
            stats = result["statistics"]
            print(f"\n{result['label']}:")
            print(f"  Average time between shots: {stats['mean_time_between_shots']:.3f}s")
            print(f"  Shot consistency (std dev): {stats['std_dev']:.3f}s")
    
    return results


if __name__ == "__main__":
    # Example usage for single video
    print("Tennis Ball Shot Pacing Analyzer")
    print("="*60)
    
    # Single video analysis
    video_path = input("\nEnter path to tennis video file: ").strip()
    
    if Path(video_path).exists():
        analyzer = TennisBallAnalyzer(video_path)
        results = analyzer.analyze_video(visualize=True)
        analyzer.print_summary(results)
    else:
        print(f"Error: Video file not found: {video_path}")
    
    # Uncomment below to compare multiple videos:
    """
    amateur_video = "amateur_tennis.mp4"
    pro_video = "professional_tennis.mp4"
    
    compare_videos(
        [amateur_video, pro_video],
        labels=["Amateur", "Professional"]
    )
    """