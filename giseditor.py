import pandas as pd
import geopandas as gpd
from shapely import wkt
from shapely.ops import transform
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import matplotlib.pyplot as plt

current_file = None
gdf = None
df_input = None


# coordinate transform
def transform_coords(x, y, swap, round_opt, decimals):

    if swap:
        x, y = y, x

    if round_opt:
        x = round(x, decimals)
        y = round(y, decimals)

    return (x, y)


# geometry processing
def process_geometry(geom, swap, round_opt, decimals):

    g = wkt.loads(geom)

    new_geom = transform(
        lambda x, y, z=None: transform_coords(x, y, swap, round_opt, decimals),
        g
    )

    return new_geom


# load csv
def load_csv():

    global current_file, df_input

    file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])

    if not file_path:
        return

    try:

        df_input = pd.read_csv(file_path)

        geom_dropdown["values"] = list(df_input.columns)
        geom_dropdown.current(0)

        current_file = file_path

        input_preview.delete(1.0, tk.END)
        input_preview.insert(tk.END, df_input.head().to_string())

        messagebox.showinfo("Loaded", "CSV loaded successfully")

    except Exception as e:
        messagebox.showerror("Error", str(e))


# process geometry
def process_csv():

    global gdf

    if df_input is None:
        messagebox.showerror("Error", "Load CSV first")
        return

    try:

        df = df_input.copy()

        geom_col = geom_column.get()

        swap = swap_var.get()
        round_opt = round_var.get()
        decimals = int(decimal_entry.get())

        # replace geometry in same column
        df[geom_col] = df[geom_col].apply(
            lambda g: process_geometry(g, swap, round_opt, decimals)
        )

        gdf = gpd.GeoDataFrame(df, geometry=geom_col)

        # show output preview
        preview_df = gdf.copy()
        preview_df[geom_col] = preview_df[geom_col].apply(lambda g: g.wkt)

        output_preview.delete(1.0, tk.END)
        output_preview.insert(tk.END, preview_df.head().to_string())

        messagebox.showinfo("Success", "Geometry processed")

    except Exception as e:
        messagebox.showerror("Error", str(e))


# preview map
def preview_map():

    if gdf is None:
        messagebox.showerror("Error", "Process data first")
        return

    gdf.plot()
    plt.title("Geometry Preview")
    plt.show()


# export csv
def export_csv():

    if gdf is None:
        messagebox.showerror("Error", "Process data first")
        return

    save_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV", "*.csv")]
    )

    if save_path:

        df_export = gdf.copy()

        geom_col = gdf.geometry.name

        df_export[geom_col] = df_export[geom_col].apply(lambda g: g.wkt)

        df_export.to_csv(save_path, index=False)

        messagebox.showinfo("Exported", "CSV saved")


# export geojson
def export_geojson():

    if gdf is None:
        messagebox.showerror("Error", "Process data first")
        return

    save_path = filedialog.asksaveasfilename(
        defaultextension=".geojson",
        filetypes=[("GeoJSON", "*.geojson")]
    )

    if save_path:

        gdf.to_file(save_path, driver="GeoJSON")

        messagebox.showinfo("Exported", "GeoJSON saved")


# export shapefile
def export_shapefile():

    if gdf is None:
        messagebox.showerror("Error", "Process data first")
        return

    save_path = filedialog.asksaveasfilename(
        defaultextension=".shp",
        filetypes=[("Shapefile", "*.shp")]
    )

    if save_path:

        gdf.to_file(save_path)

        messagebox.showinfo("Exported", "Shapefile saved")


# GUI
app = tk.Tk()
app.title("GIS Geometry Editor")
app.geometry("720x620")

tk.Label(app, text="GIS Geometry Editor", font=("Arial", 14)).pack(pady=10)

tk.Button(app, text="Load CSV", command=load_csv).pack()

tk.Label(app, text="Geometry Column").pack()

geom_column = tk.StringVar()

geom_dropdown = ttk.Combobox(app, textvariable=geom_column, width=40)
geom_dropdown.pack(pady=5)

swap_var = tk.BooleanVar()

tk.Checkbutton(
    app,
    text="Swap Coordinates (XY ↔ YX)",
    variable=swap_var
).pack()

round_var = tk.BooleanVar()

tk.Checkbutton(
    app,
    text="Round Coordinates",
    variable=round_var
).pack()

tk.Label(app, text="Decimal Places").pack()

decimal_entry = tk.Entry(app, width=10)
decimal_entry.insert(0, "6")
decimal_entry.pack(pady=5)

tk.Button(app, text="Process Geometry", command=process_csv).pack(pady=10)

tk.Label(app, text="Input Preview (First 5 Rows)").pack()

input_preview = tk.Text(app, height=6, width=85)
input_preview.pack()

tk.Label(app, text="Output Preview (First 5 Rows)").pack()

output_preview = tk.Text(app, height=6, width=85)
output_preview.pack()

tk.Button(app, text="Preview Map", command=preview_map).pack(pady=5)

tk.Button(app, text="Export CSV", command=export_csv).pack(pady=2)

tk.Button(app, text="Export GeoJSON", command=export_geojson).pack(pady=2)

tk.Button(app, text="Export Shapefile", command=export_shapefile).pack(pady=2)

app.mainloop()
