# Nearest Neighbor Classifier with Feature Selection

A nearest-neighbor classifier built from scratch in Python, paired with two greedy feature-selection searches: **Forward Selection** and **Backward Elimination**. Every candidate feature subset is scored with **leave-one-out cross-validation**, and the search keeps the subset that classifies most accurately.

Built for CS170 (Introduction to Artificial Intelligence) at UC Riverside, Spring 2023. Uses only the Python standard library.

## Results

| Dataset | Default rate | All features | Forward Selection | Backward Elimination |
|---|---|---|---|---|
| Small (100 × 10) | 0.80 | 0.66 | **0.95** with features {5, 3} | 0.80 with 7 features {1, 3, 4, 5, 6, 7, 9} |
| Large (1000 × 40) | 0.836 | 0.721 | **0.98** with features {16, 30} | 0.763 with 37 features (all except 6, 11, 39) |

*Default rate* is the accuracy of always guessing the most common class. All numbers come from running this repository's code on the included datasets.

**Takeaways**

- **Most features are noise.** Using all 40 features scores *below* the default rate (0.72 vs. 0.84). Two well-chosen features score 0.98.
- **Forward Selection won on both datasets.** It found a tiny subset with much higher accuracy, and on the large dataset it finished in about 2 minutes, versus about 14 for Backward Elimination.
- **Backward Elimination got stuck.** It stopped at 7 of 10 features on the small dataset and 37 of 40 on the large one, never beating the default rate. With dozens of noisy features in play, removing any single one barely changes the distances, so the search quits early and never reaches the strong pairs that Forward Selection found by building up from nothing. This is the classic weakness of a greedy search: each step only looks one move ahead.

## How It Works

1. **Load and normalize:** each feature is min-max scaled to [0, 1], so features with large ranges don't dominate the distance.
2. **Classify:** each instance takes the class of its nearest neighbor by Euclidean distance over the chosen features.
3. **Validate with leave-one-out:** each of the *n* instances is classified using the other *n − 1*, and accuracy is the fraction classified correctly.
4. **Search for features** with one of two greedy strategies:

### Forward Selection
Start with **no features**. At each step, try adding each unused feature and keep the one that gives the highest accuracy. Stop when no addition improves accuracy.

- **Pros:** small, interpretable subsets; fast when only a few features matter.
- **Cons:** greedy, so it can miss combinations that only help together; a very small subset may overfit.

### Backward Elimination
Start with **all features**. At each step, try removing each feature and drop the one whose removal improves accuracy the most. Stop when no removal improves accuracy.

- **Pros:** keeps more features, so it is less likely to overfit a tiny subset.
- **Cons:** each evaluation uses nearly every feature, so it is much slower; it can stop at a local optimum, as on the small dataset above.

## Datasets

| Dataset | Instances | Features |
|---|---|---|
| `datasets/Small_dataset.txt` | 100 | 10 |
| `datasets/Large_dataset.txt` | 1000 | 40 |

Each row is one instance: the first column is the true class (`1` or `2`), and the remaining columns are feature values.

![Dataset summary](images/dataTable.png)

![Large dataset scatter plot](images/large_scatter.png)

![Small dataset scatter plot](images/small_scatter.png)

## Is Feature Selection Worth It?

Feature selection improved accuracy dramatically here, and it also makes future classification faster, because fewer features means cheaper distance calculations. The search itself is costly, though. When the accuracy gain is small, it may not justify the cost. Whether it pays off depends on the accuracy you need, whether the chosen subset will carry over to new data, and how much the feature values vary.

Forward Selection tends to produce a simpler model with higher accuracy, but a very small subset can be overfitted to the data it was chosen on. Backward Elimination narrows the features less aggressively, which lowers that risk.

## Running It

Requires Python 3. Run from the repository root:

```bash
python src/main.py
```

You will be prompted for a dataset file name (looked up in `datasets/`) and a search method:

```
 filename: Small_dataset.txt
choose one:   1. Forward Selection   2: Backwards Elmination   3. Test Subset of Features   4. Visualize Feature Pair
-> 1
```

Option 3 scores a feature subset you type in, e.g. `5 3`.

Option 4 prompts for an X and Y feature (e.g. `5` and `3`), plots every instance in a 2D scatter plot colored by class, and saves the result as an SVG file under `plots/`. It renders the plot with the Python standard library, so no extra packages are needed.

## Project Structure

```
src/
├── main.py           # Interactive entry point
├── Data.py           # Loading, min-max normalization, default rate
├── Node.py           # One instance: its class, features, and sorted neighbors
├── NN_Classifier.py  # Euclidean distance and pairwise distance computation
├── Validator.py      # Leave-one-out cross-validation
├── Search.py         # Forward Selection and Backward Elimination
└── Visualizer.py     # 2D scatter plot export (SVG, standard library only)
```
