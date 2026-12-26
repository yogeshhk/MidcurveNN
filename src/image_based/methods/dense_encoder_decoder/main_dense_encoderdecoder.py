import os
import sys

# Add the project root directory to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(project_root)
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))  # image_based/

from utils.prepare_data import get_training_data, shape_holdout_indices
from utils.prepare_plots import save_results_grid_images

from methods.dense_encoder_decoder.build_dense_encoderdecoder_model import dense_encoderdecoder
import numpy as np

DATA_FOLDER = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'image-pairs')

if __name__ == "__main__":
    profile_gray_objs, midcurve_gray_objs, shapes = get_training_data(
        datafolder=DATA_FOLDER, return_shapes=True)

    # Held-out split by base shape (analysis_report.md Bug 7): no variant of the test shape is
    # trained on, and the test samples are variants of that unseen shape.
    train_indices, test_indices = shape_holdout_indices(shapes)

    test_profiles_raw = [profile_gray_objs[i] for i in test_indices]
    test_gt_raw       = [midcurve_gray_objs[i] for i in test_indices]
    train_profiles_raw = [profile_gray_objs[i] for i in train_indices]
    train_midcurve_raw = [midcurve_gray_objs[i] for i in train_indices]

    profile_gray_objs  = np.asarray(train_profiles_raw) / 255.
    midcurve_gray_objs = np.asarray(train_midcurve_raw) / 255.
    test_gray_images   = np.asarray(test_profiles_raw)  / 255.
    test_gt_midcurves  = np.asarray(test_gt_raw)        / 255.

    endec = dense_encoderdecoder()
    retrain_model = True
    endec.train(profile_gray_objs, midcurve_gray_objs, retrain_model)

    original_profile_imgs, predicted_midcurve_imgs = endec.predict(test_gray_images)

    RESULTS_DIR = os.path.join(os.path.dirname(__file__), 'results')
    os.makedirs(RESULTS_DIR, exist_ok=True)
    save_results_grid_images(
        original_profile_imgs, test_gt_midcurves, predicted_midcurve_imgs,
        save_path=os.path.join(RESULTS_DIR, 'results_grid.png'),
        title='Dense Encoder-Decoder – Midcurve Results'
    )