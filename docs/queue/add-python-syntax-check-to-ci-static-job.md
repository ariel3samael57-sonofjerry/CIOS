# Add Python Syntax Check To Ci Static Job

<!-- drafted by the CIOS dev queue (job #1647, model tier mid); merged on green CI, reported -->
## Add Python syntax check to CI static job

To ensure that our Python scripts remain syntactically correct, we need to integrate a Python syntax check into our continuous integration (CI) pipeline. This can be achieved by adding a `py_compile` and `compileall` step to our `.github/workflows/build.yml` static job.

Here's how you can modify the workflow:


name: Build

on:
  pull_request:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
    - name: Checkout code
      uses: actions/checkout@v2

    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.x'

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt

    - name: Compile Python scripts
      run: |
        python -m py_compile .
        python -m compileall .

    - name: Run tests
      run: |
        pytest


This modification adds two new steps to the `build` job:
1. **Compile Python scripts**: Uses `py_compile` to check individual Python files for syntax errors.
2. **Run tests**: Executes any unit tests using `pytest`.

If there is a syntax error in any of the Python files, the `py_compile` step will fail, causing the CI job to fail. This ensures that all Python scripts are free of syntax errors before they reach the testing phase.

To verify that this works as expected, you can intentionally introduce a syntax error in one of your Python files and submit a test pull request. The CI job should then fail, indicating that the syntax error was detected. Once the error is fixed, the job should pass again.
