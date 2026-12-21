"""Show every CRUD action on the predictions table.

The example adds one row, changes it and deletes it, so saved predictions stay as they were.
"""
from contextlib import closing

from prediction_data_object import PredictionDataObject

with closing(PredictionDataObject()) as predictions:
    # [C]RUD
    new_id = predictions.create("2026-07-15", 32, 65, 15, 1001, "2026-07-16", 32.4)
    print(f"Prediction {new_id} was added")

    # C[R]UD
    print("\nPREDICTION BY ID:")
    print(predictions.get_by_id(new_id))
    print(f"\nNumber of saved predictions: {len(predictions.get_all())}")

    # CR[U]D
    predictions.update(new_id, "2026-07-15", 33, 60, 12, 1002, "2026-07-16", 33.3)
    print("\nAFTER UPDATE:")
    print(predictions.get_by_id(new_id))

    # CRU[D]
    predictions.delete(new_id)
    print("\nAFTER DELETE:")
    print(predictions.get_by_id(new_id))
