
import matplotlib.pyplot as plt

def generate_chart(data, symbol):
    df=data["prices_df"]
    path="chart.png"
    plt.figure(figsize=(10,4))
    plt.plot(df["price"])
    plt.title(symbol.upper()+" - Ultimi 30 Giorni")
    plt.grid(True)
    plt.savefig(path)
    plt.close()
    return path
