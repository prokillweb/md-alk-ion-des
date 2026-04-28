import matplotlib.pyplot as plt

def plot_data(x, y, x_label: str, y_label: str, title: str, colour='b', label=None):
	"""
	Plot the given data using Matplotlib.
	Parameters:
	x (list): The x-axis data points.
	y (list): The y-axis data points.
	x_label (str): The label for the x-axis.
	y_label (str): The label for the y-axis.
	title (str): The title for the plot.
	colour (str): The color for the plot line.
	label (str): The label for the legend.
	"""
	plt.figure(figsize=(10, 5))
	plt.plot(x, y, color=colour, linewidth=1.5, label=label)
	plt.xlabel(x_label)
	plt.ylabel(y_label)
	plt.title(title)
	plt.grid(True)
	if label:
		plt.legend()
	plt.show()
	plt.close()
