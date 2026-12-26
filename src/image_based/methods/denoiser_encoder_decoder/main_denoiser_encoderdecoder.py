import os
import sys

# Add the project root directory to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(project_root)
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))  # image_based/

from utils.prepare_data import get_training_data, shape_holdout_indices
from utils.prepare_plots import save_results_grid_images
from methods.denoiser_encoder_decoder.build_denoiser_encoderdecoder_model import denoiser_encoderdecoder
from methods.simple_encoder_decoder.build_simple_encoderdecoder_model import simple_encoderdecoder
import numpy as np

DATA_FOLDER = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'image-pairs')

if __name__ == "__main__":
    profile_gray_objs, midcurve_gray_objs, shapes = get_training_data(
        datafolder=DATA_FOLDER, return_shapes=True)

    # Held-out split by base shape (analysis_report.md Bug 7): no variant of the test shape is
    # trained on, and the test samples are variants of that unseen shape.
    train_indices, test_indices = shape_holdout_indices(shapes)

    train_profile_objs  = np.asarray([profile_gray_objs[i] for i in train_indices])  / 255.
    train_midcurve_objs = np.asarray([midcurve_gray_objs[i] for i in train_indices]) / 255.
    test_profile_objs   = np.asarray([profile_gray_objs[i] for i in test_indices])   / 255.
    test_midcurve_objs  = np.asarray([midcurve_gray_objs[i] for i in test_indices])  / 255.

    endec = simple_encoderdecoder()
    endec.train(train_profile_objs, train_midcurve_objs)
    _, train_noisy_predicted = endec.predict(train_profile_objs)
    _, test_noisy_predicted  = endec.predict(test_profile_objs)

    denoiser = denoiser_encoderdecoder()
    retrain_model = True
    denoiser.train(train_noisy_predicted, train_midcurve_objs, retrain_model)

    original_noisy_imgs, clean_predicted_imgs = denoiser.predict(test_noisy_predicted)
    sample_gt = test_midcurve_objs

    RESULTS_DIR = os.path.join(os.path.dirname(__file__), 'results')
    os.makedirs(RESULTS_DIR, exist_ok=True)
    # Cols: Noisy stage-1 output | GT clean midcurve | Denoiser prediction
    save_results_grid_images(
        original_noisy_imgs, sample_gt, clean_predicted_imgs,
        save_path=os.path.join(RESULTS_DIR, 'results_grid.png'),
        title='Denoiser Encoder-Decoder – Results (Noisy | GT | Denoised)'
    )
