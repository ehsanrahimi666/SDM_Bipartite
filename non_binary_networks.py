import tkinter as tk
from tkinter import filedialog
import os
import rasterio
import csv

def process_data(plants_path, pollinators_path, output_folder):
    plant_files = [os.path.join(plants_path, f) for f in os.listdir(plants_path) if f.endswith('.tif')]
    pollinator_files = [os.path.join(pollinators_path, f) for f in os.listdir(pollinators_path) if f.endswith('.tif')]

    plants = [rasterio.open(file) for file in plant_files]
    pollinators = [rasterio.open(file) for file in pollinator_files]

    plant_layer_names = [os.path.splitext(os.path.basename(file))[0] for file in plant_files]
    pollinator_layer_names = [os.path.splitext(os.path.basename(file))[0] for file in pollinator_files]

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Use the first plant raster as reference for bounds and shape
    ref_plant = plants[0]
    bounds = ref_plant.bounds
    xmin, ymin, xmax, ymax = bounds.left, bounds.bottom, bounds.right, bounds.top
    x_res, y_res = ref_plant.res
    nrow, ncol = ref_plant.shape

    x_increment = (xmax - xmin) / ncol
    y_increment = (ymax - ymin) / nrow

    for i in range(ncol * nrow):
        row_idx = i // ncol
        col_idx = i % ncol

        cell_center_x = xmin + (col_idx + 0.5) * x_increment
        cell_center_y = ymax - (row_idx + 0.5) * y_increment

        cell_name = f"Lat{cell_center_y:.4f}_Lon{cell_center_x:.4f}"
        print(f"Processing cell {cell_name}")

        # Initialize interaction matrix
        interaction_matrix = [[0.0 for _ in range(len(pollinators))] for _ in range(len(plants))]

        for j, plnt in enumerate(plants):
            plnt_val = plnt.read(1)[row_idx, col_idx]
            for k, pol in enumerate(pollinators):
                pol_val = pol.read(1)[row_idx, col_idx]
                interaction_matrix[j][k] = round(plnt_val * pol_val, 4)

        # Write matrix to CSV
        csv_filename = os.path.join(output_folder, f"{cell_name}.csv")
        with open(csv_filename, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([''] + pollinator_layer_names)
            for j, row_name in enumerate(plant_layer_names):
                writer.writerow([row_name] + interaction_matrix[j])

        print(f"Saved interaction matrix for {cell_name}")

def run_script():
    plants_path = entry_plants.get()
    pollinators_path = entry_pollinators.get()
    output_path = entry_output.get()

    if not os.path.isdir(plants_path) or not os.path.isdir(pollinators_path) or not os.path.isdir(output_path):
        status_label.config(text="Please select valid folders.")
        return

    process_data(plants_path, pollinators_path, output_path)
    status_label.config(text="Script executed successfully.")

def browse_plants_folder():
    folder_path = filedialog.askdirectory()
    if folder_path:
        entry_plants.delete(0, tk.END)
        entry_plants.insert(0, folder_path)

def browse_pollinators_folder():
    folder_path = filedialog.askdirectory()
    if folder_path:
        entry_pollinators.delete(0, tk.END)
        entry_pollinators.insert(0, folder_path)

def browse_output_folder():
    folder_path = filedialog.askdirectory()
    if folder_path:
        entry_output.delete(0, tk.END)
        entry_output.insert(0, folder_path)

# Tkinter GUI
root = tk.Tk()
root.title("Probabilistic Plant-Pollinator Interaction Extractor")

# Plants folder
tk.Label(root, text="Plants Folder").grid(row=0, column=0, padx=10, pady=5, sticky="e")
entry_plants = tk.Entry(root, width=50)
entry_plants.grid(row=0, column=1, padx=10, pady=5)
tk.Button(root, text="Browse", command=browse_plants_folder).grid(row=0, column=2, padx=10, pady=5)

# Pollinators folder
tk.Label(root, text="Pollinators Folder").grid(row=1, column=0, padx=10, pady=5, sticky="e")
entry_pollinators = tk.Entry(root, width=50)
entry_pollinators.grid(row=1, column=1, padx=10, pady=5)
tk.Button(root, text="Browse", command=browse_pollinators_folder).grid(row=1, column=2, padx=10, pady=5)

# Output folder
tk.Label(root, text="Output Folder").grid(row=2, column=0, padx=10, pady=5, sticky="e")
entry_output = tk.Entry(root, width=50)
entry_output.grid(row=2, column=1, padx=10, pady=5)
tk.Button(root, text="Browse", command=browse_output_folder).grid(row=2, column=2, padx=10, pady=5)

# Run button and status
tk.Button(root, text="Run", command=run_script).grid(row=3, column=0, columnspan=3, pady=10)
status_label = tk.Label(root, text="", fg="green")
status_label.grid(row=4, column=0, columnspan=3)

root.mainloop()
