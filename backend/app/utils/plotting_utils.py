import matplotlib.pyplot as plt

def save_map(
    image,
    title,
    output_file
):

    plt.figure(
        figsize=(8,8)
    )

    plt.imshow(
        image,
        cmap="viridis"
    )

    plt.colorbar()

    plt.title(title)

    plt.savefig(
        output_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()