import cv2
import face_recognition
import numpy as np
from datetime import datetime
import os
from config import Config

class FaceRecognitionSystem:
    """Utility class for face recognition operations"""
    
    def __init__(self):
        self.tolerance = Config.FACE_RECOGNITION_TOLERANCE
        self.camera_index = Config.CAMERA_INDEX
    
    def capture_face_images(self, employee_id, num_samples=5):
        """
        Capture multiple face images from webcam
        Returns: list of image paths
        """
        video_capture = cv2.VideoCapture(self.camera_index)
        captured_images = []
        count = 0
        
        print(f"Starting face capture for employee {employee_id}...")
        
        while count < num_samples:
            ret, frame = video_capture.read()
            if not ret:
                print("Failed to capture frame")
                break
            
            # Detect faces in the frame
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            
            # Display the frame
            cv2.putText(frame, f"Captured: {count}/{num_samples}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            if len(face_locations) > 0:
                # Draw rectangle around face
                for (top, right, bottom, left) in face_locations:
                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            cv2.imshow('Face Capture - Press SPACE to capture', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            # Press SPACE to capture
            if key == ord(' ') and len(face_locations) > 0:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                filename = f"{employee_id}_{timestamp}.jpg"
                filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
                
                cv2.imwrite(filepath, frame)
                captured_images.append(filepath)
                count += 1
                print(f"Captured image {count}/{num_samples}")
            
            # Press ESC to cancel
            elif key == 27:
                print("Capture cancelled")
                break
        
        video_capture.release()
        cv2.destroyAllWindows()
        
        return captured_images
    
    def generate_face_encoding(self, image_path):
        """
        Generate face encoding from image
        Returns: face encoding (numpy array) or None
        """
        try:
            image = face_recognition.load_image_file(image_path)
            face_encodings = face_recognition.face_encodings(image)
            
            if len(face_encodings) > 0:
                return face_encodings[0]
            else:
                print(f"No face found in {image_path}")
                return None
        except Exception as e:
            print(f"Error generating encoding: {e}")
            return None
    
    def compare_faces(self, known_encodings, face_encoding_to_check):
        """
        Compare face encoding with known encodings
        Returns: (match_found, employee_id, confidence)
        """
        if not known_encodings:
            return False, None, 0.0
        
        # Extract encodings and employee IDs
        encodings = [enc for enc, _ in known_encodings]
        employee_ids = [emp_id for _, emp_id in known_encodings]
        
        # Compare faces
        matches = face_recognition.compare_faces(encodings, face_encoding_to_check, 
                                                tolerance=self.tolerance)
        face_distances = face_recognition.face_distance(encodings, face_encoding_to_check)
        
        if True in matches:
            best_match_index = np.argmin(face_distances)
            if matches[best_match_index]:
                confidence = 1 - face_distances[best_match_index]
                return True, employee_ids[best_match_index], confidence
        
        return False, None, 0.0
    
    def recognize_face_from_camera(self, known_encodings):
        """
        Real-time face recognition from camera
        Returns: (employee_id, confidence) or (None, 0.0)
        """
        video_capture = cv2.VideoCapture(self.camera_index)
        recognized = False
        employee_id = None
        confidence = 0.0
        
        print("Starting face recognition... Press 'q' to quit")
        
        while not recognized:
            ret, frame = video_capture.read()
            if not ret:
                break
            
            # Convert to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Find faces
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            for face_encoding, face_location in zip(face_encodings, face_locations):
                # Compare with known faces
                match_found, emp_id, conf = self.compare_faces(known_encodings, face_encoding)
                
                if match_found:
                    recognized = True
                    employee_id = emp_id
                    confidence = conf
                    
                    # Draw rectangle and label
                    top, right, bottom, left = face_location
                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                    cv2.putText(frame, f"Match! ID: {emp_id} ({conf:.2%})", 
                               (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                               0.6, (0, 255, 0), 2)
                else:
                    # Draw rectangle for unknown face
                    top, right, bottom, left = face_location
                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
                    cv2.putText(frame, "Unknown", (left, top - 10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            cv2.imshow('Face Recognition - Press Q to quit', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q') or recognized:
                break
        
        video_capture.release()
        cv2.destroyAllWindows()
        
        return employee_id, confidence
    
    def detect_face_in_frame(self, frame):
        """
        Detect if a face is present in the frame
        Returns: (face_found, face_location, face_encoding)
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame)
        
        if len(face_locations) > 0:
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            if len(face_encodings) > 0:
                return True, face_locations[0], face_encodings[0]
        
        return False, None, None
