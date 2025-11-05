import sys
print("Python executable:", sys.executable)
print("Python path:", sys.path)

try:
    from backend.technical_analysis import TechnicalAnalysis
    print("TechnicalAnalysis imported successfully")
    ta = TechnicalAnalysis()
    print("TechnicalAnalysis instance created successfully")
except ImportError as e:
    print("Failed to import TechnicalAnalysis:", e)

try:
    from backend.bos_detector import BOSDetector
    print("BOSDetector imported successfully")
    bos = BOSDetector()
    print("BOSDetector instance created successfully")
except ImportError as e:
    print("Failed to import BOSDetector:", e)

try:
    import numpy as np
    print("Numpy version:", np.__version__)
except ImportError as e:
    print("Failed to import numpy:", e)