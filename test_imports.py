import sys
print("Python executable:", sys.executable)
print("Python path:", sys.path)

try:
    import pandas as pd
    print("Pandas version:", pd.__version__)
except ImportError as e:
    print("Failed to import pandas:", e)

try:
    import numpy as np
    print("Numpy version:", np.__version__)
except ImportError as e:
    print("Failed to import numpy:", e)

try:
    from backend.technical_analysis import TechnicalAnalysis
    print("TechnicalAnalysis imported successfully")
except ImportError as e:
    print("Failed to import TechnicalAnalysis:", e)