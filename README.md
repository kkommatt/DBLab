# 🚀 Static Hash File Simulation

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

This project is a Python-based simulation of a **static hash file structure**, developed for a NoSQL database systems lab. It models the core principles of hash-based storage, implementing the **division method** for key addressing and a **separate overflow area** for collision resolution.

The simulation is designed to process `insert`, `select`, and `delete` commands from an input file. It also includes a diagnostic module to analyze key distribution, identify file density, and visualize "hotspots" (zones of high clustering).

## ⚙️ How It Works: Core Architecture

This model simulates a file system with a fixed-size primary storage area and a dynamic overflow area.

1.  **Primary Area (`main_area`):** A fixed-size Python list (`[None] * 5000`) representing the primary data file. Each index in this list is a "bucket" or "slot."
2.  **Overflow Area (`overflow_area`):** A separate, dynamic list (`[]`) that stores any record whose "home" address (calculated by the hash function) is already occupied in the `main_area`.

### Hashing and Collision Strategy

* **Hash Function (Division Method):** The address for a given key is calculated using `index = key % 4999`. The prime divisor `4999` is chosen to be close to the file size (`5000`) to help promote a uniform distribution.
* **Collision Resolution (Separate Chaining):** This model uses a simplified version of separate chaining.
    * **Insert:** If `main_area[index]` is empty, the record is placed there. If it is occupied (a collision), the new record is appended to the *global* `overflow_area`.
    * **Select/Delete:** The system performs a **two-phase lookup**.
        1.  It first checks the "home" address at `main_area[index]`.
        2.  If the record is not found there (either the slot is empty or holds a different key), the system performs a **linear search** through the *entire* `overflow_area` to find the key.

## 🔧 Setup and Usage

### 1. Prerequisites

The main script requires `matplotlib` for data visualization.

```bash
pip install matplotlib
````

### 2\. Input Data

The simulation is driven by a `commands.txt` file. This project also includes a data generator (`generator.py` - *you can rename your generator script*) to produce a test file with a specific key distribution, including "hotspots."

The `commands.txt` file must follow this format:

```
command/key/data
```

  * **Insert:** `insert/12345/John Doe|1990-01-01|123 Main St|`
  * **Select:** `select/12345/`
  * **Delete:** `delete/12345/`

### 3\. Running the Simulation

To run the simulation, simply execute the main Python script. It will process the `commands.txt` file in the same directory and print the results.

```bash
python main.py
```

## 📊 Results and Analysis

After processing all commands, the program outputs a summary of the file's state and a density analysis.

### Example Output

```
=== BERKELEY DB MODEL: HospitalDB ===
DELETE 37567 → successfully
SELECT 28387 → Oliynyk Sofia Petrovych|1965-04-30|Vyl. Tsentralna, 2|
SELECT 75194 → Shevchenko Maria Mykolayovych|1947-09-18|Vyl. Tsentralna, 94|

📊 Main file filled with 603 records
📦 Overflow area: 240 records

🔍 High-density zones:
  from 100 to 200 (density ≥ 0.55)

Process finished with exit code 0
```

### 📈 Analysis of Results

The output provides a clear insight into the hash function's performance.

  * **Main vs. Overflow:** The key metric is the ratio of records in the `main_area` (603) to the `overflow_area` (240). Despite the main file being only **\~12% full** (603 / 5000), a total of **240 records (28.5% of all data)** were forced into overflow.
  * **Clustering:** This high overflow count, combined with the discovery of a **high-density zone** (at addresses 100-200), strongly indicates that the hash function performed poorly on the given dataset. Instead of a uniform distribution, it created significant **key clustering**.
  * **Performance Implication:** This clustering degrades performance. While a successful `select` from the main area is $O(1)$, any `select` or `delete` for one of the 240 records in the overflow area degrades to $O(N)$ (where $N$ is the size of the overflow area) due to the required linear search.

This simulation effectively demonstrates a core challenge of static hashing: its performance is highly sensitive to the uniformity of the input key distribution.

## 📄 License

This project is licensed under the **MIT License**. See the `LICENSE` file for details.
