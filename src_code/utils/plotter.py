import matplotlib.pyplot as plt

def plot_data(x, y, x_label: str, y_label: str, title: str, colour='b', label=None):
	"""The standardised plotting function for consistent figures"""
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
