# Super Variants

## Installation

### Python Dependencies

We recommend using [uv](https://docs.astral.sh/uv/) to resolve the Python dependencies.
Once you have uv installed, run 

```bash
uv sync
```

in your command line, and all dependencies should be automatically installed.
Further uv creates a virtual environment under `/.venv` which you can use to run the application.

### Gurobi License

The original code uses [Gurobi](https://www.gurobi.com/) as a linear program (LP) solver.
To use Gurobi, you are required to have a **valid** license for Gurobi version 13.

As an academic user, you can, however, request a free license under [https://www.gurobi.com/academics](https://www.gurobi.com/academics).

## Usage

To use the super variants framework, do the following: