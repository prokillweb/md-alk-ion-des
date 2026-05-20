from matplotlib import pyplot as plt


def plot_rdf(data, save_path: str):
    """
    Plots the Radial Distribution Function (RDF) from the
    provided data and saves the figure.
    Parameters:
    - data (tuple): The data to be plotted,
    expected to contain 'g_r' and 'r' values.
    - save_path (str): The path where the generated figure will be saved.
    """
    r = data[1]
    g_r = data[0]
    plt.figure(figsize=(10, 5))
    plt.plot(r, g_r, label='RDF', color='blue')
    plt.title('The Radial Distribution Function')
    plt.xlabel('Distance (r) [Å]')
    plt.ylabel('g(r)')
    plt.xlim(left=0)
    plt.ylim(bottom=0)
    plt.grid(True)
    plt.savefig(f"{save_path}.png", dpi=300)
    plt.close()
