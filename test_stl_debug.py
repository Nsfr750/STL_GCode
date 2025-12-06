#!/usr/bin/env python3
"""
Simple test script to debug STL loading and visualization.
"""
import sys
import os
import logging
import numpy as np
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set up detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('stl_debug.log', mode='w')
    ]
)

logger = logging.getLogger(__name__)

def test_stl_file_loading():
    """Test loading and parsing an STL file."""
    logger.info("=== STL File Loading Test ===")
    
    # Test with one of the STL files
    stl_files = [
        "STL/CAP.stl",
        "STL/tappo.stl"
    ]
    
    for stl_file in stl_files:
        if os.path.exists(stl_file):
            logger.info(f"Testing file: {stl_file}")
            test_file(stl_file)
        else:
            logger.warning(f"File not found: {stl_file}")

def test_file(file_path):
    """Test a specific STL file."""
    try:
        # Test 1: Basic file info
        logger.info(f"--- Testing {file_path} ---")
        file_size = os.path.getsize(file_path)
        logger.info(f"File size: {file_size} bytes")
        
        # Test 2: Try to read with numpy-stl
        try:
            logger.info("Testing with numpy-stl...")
            from stl import mesh
            stl_mesh = mesh.Mesh.from_file(file_path)
            logger.info(f"numpy-stl loaded successfully!")
            logger.info(f"Number of vectors: {len(stl_mesh.vectors)}")
            logger.info(f"Vectors shape: {stl_mesh.vectors.shape}")
            logger.info(f"Min bounds: {np.min(stl_mesh.vectors, axis=(0,1))}")
            logger.info(f"Max bounds: {np.max(stl_mesh.vectors, axis=(0,1))}")
            
            # Test 3: Extract vertices and faces
            vertices = stl_mesh.vectors.reshape(-1, 3)
            num_triangles = len(stl_mesh.vectors)
            faces = np.arange(num_triangles * 3).reshape(num_triangles, 3)
            
            logger.info(f"Extracted {len(vertices)} vertices and {len(faces)} faces")
            logger.info(f"Vertices shape: {vertices.shape}")
            logger.info(f"Faces shape: {faces.shape}")
            
            return True
            
        except Exception as e:
            logger.error(f"numpy-stl failed: {e}", exc_info=True)
            
        # Test 4: Try with our STL processor
        try:
            logger.info("Testing with our STL processor...")
            from scripts.stl_processor import MemoryEfficientSTLProcessor
            
            processor = MemoryEfficientSTLProcessor(file_path)
            processor.open()
            
            logger.info(f"STL processor opened successfully!")
            logger.info(f"Number of triangles: {processor._header.num_triangles}")
            logger.info(f"File format: {'Binary' if processor._is_binary else 'ASCII'}")
            
            # Read a few triangles
            triangles_read = 0
            vertices_list = []
            for triangle in processor.iter_triangles():
                vertices_list.extend(triangle.vertices)
                triangles_read += 1
                if triangles_read >= 10:  # Just read first 10 for testing
                    break
            
            if vertices_list:
                vertices = np.array(vertices_list)
                logger.info(f"Read {triangles_read} triangles, {len(vertices)} vertices")
                logger.info(f"Vertices range: {np.min(vertices, axis=0)} to {np.max(vertices, axis=0)}")
            
            processor.close()
            return True
            
        except Exception as e:
            logger.error(f"STL processor failed: {e}", exc_info=True)
            
    except Exception as e:
        logger.error(f"General error testing {file_path}: {e}", exc_info=True)
        
    return False

def test_visualization():
    """Test the visualization components."""
    logger.info("=== Visualization Test ===")
    
    try:
        # Test matplotlib import
        logger.info("Testing matplotlib...")
        import matplotlib
        matplotlib.use('Qt5Agg')  # Use Qt5 backend
        import matplotlib.pyplot as plt
        from mpl_toolkits.mplot3d import Axes3D
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection
        logger.info("Matplotlib imported successfully")
        
        # Test creating a simple 3D plot
        fig = plt.figure()
        ax = fig.add_subplot(111, projection='3d')
        
        # Create a simple test triangle
        vertices = np.array([
            [0, 0, 0],
            [1, 0, 0], 
            [0.5, 1, 0]
        ])
        faces = np.array([[0, 1, 2]])
        
        # Create mesh collection
        triangles = vertices[faces]
        mesh_collection = Poly3DCollection(triangles, alpha=0.8, facecolor='lightblue', edgecolor='black')
        ax.add_collection3d(mesh_collection)
        
        # Set limits
        ax.set_xlim(-0.5, 1.5)
        ax.set_ylim(-0.5, 1.5)
        ax.set_zlim(-0.5, 0.5)
        
        logger.info("Simple 3D plot created successfully")
        plt.close(fig)
        
        return True
        
    except Exception as e:
        logger.error(f"Visualization test failed: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    logger.info("Starting STL debug test...")
    
    # Test STL file loading
    loading_success = test_stl_file_loading()
    
    # Test visualization
    viz_success = test_visualization()
    
    logger.info("=== Test Summary ===")
    logger.info(f"STL Loading: {'SUCCESS' if loading_success else 'FAILED'}")
    logger.info(f"Visualization: {'SUCCESS' if viz_success else 'FAILED'}")
    
    if loading_success and viz_success:
        logger.info("All tests passed! The issue might be in the application logic.")
    else:
        logger.error("Some tests failed. Check the logs for details.")
