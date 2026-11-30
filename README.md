# Repository Coverage

[Full report](https://htmlpreview.github.io/?https://github.com/jvlab/rs-software/blob/python-coverage-comment-action-data/htmlcov/index.html)

| Name                                                   |    Stmts |     Miss |   Cover |   Missing |
|------------------------------------------------------- | -------: | -------: | ------: | --------: |
| src/repspaces/\_\_init\_\_.py                          |        0 |        0 |    100% |           |
| src/repspaces/choices/\_\_init\_\_.py                  |        0 |        0 |    100% |           |
| src/repspaces/choices/choice\_file\_combined.py        |       89 |        0 |    100% |           |
| src/repspaces/choices/choice\_file\_detailed.py        |      141 |        2 |     99% |  199, 283 |
| src/repspaces/choices/choice\_likelihoods.py           |       49 |        0 |    100% |           |
| src/repspaces/geometry/\_\_init\_\_.py                 |        0 |        0 |    100% |           |
| src/repspaces/geometry/euclidean.py                    |       24 |        3 |     88% | 34, 44-45 |
| src/repspaces/geometry/hyperbolic.py                   |       15 |        0 |    100% |           |
| src/repspaces/geometry/spherical.py                    |       18 |        0 |    100% |           |
| src/repspaces/io/\_\_init\_\_.py                       |        0 |        0 |    100% |           |
| src/repspaces/io/subset\_stimuli.py                    |      243 |        0 |    100% |           |
| src/repspaces/io/transform.py                          |      171 |        1 |     99% |       302 |
| src/repspaces/model/\_\_init\_\_.py                    |        0 |        0 |    100% |           |
| src/repspaces/model/fit\_geometric\_models.py          |      108 |       95 |     12% |43-99, 126-168, 197-245 |
| src/repspaces/scripts/\_\_init\_\_.py                  |        0 |        0 |    100% |           |
| src/repspaces/scripts/model\_fitting.py                |      136 |      113 |     17% |45-66, 70-75, 150-332, 337 |
| src/repspaces/scripts/write\_choice\_file.py           |       46 |        5 |     89% |25, 36-37, 45, 60 |
| src/repspaces/scripts/write\_choice\_file\_detailed.py |       46 |        5 |     89% |26, 37-38, 46, 88 |
| src/repspaces/utils/\_\_init\_\_.py                    |        0 |        0 |    100% |           |
| src/repspaces/utils/anchor\_coordinates.py             |       58 |        2 |     97% |     46-47 |
| src/repspaces/utils/config.py                          |        4 |        0 |    100% |           |
| src/repspaces/utils/helpers.py                         |      134 |       98 |     27% |14, 31, 36-37, 46-50, 55, 105-141, 158-204, 288-326 |
| src/repspaces/utils/logging.py                         |       21 |       14 |     33% |16-27, 35-45 |
| src/repspaces/utils/mds\_embedding.py                  |       36 |        4 |     89% |     86-89 |
| src/repspaces/utils/minimize.py                        |       25 |       20 |     20% |9-15, 24-39 |
| src/repspaces/utils/util.py                            |       95 |       15 |     84% |102-106, 124-130, 136-137, 164-165 |
| **TOTAL**                                              | **1459** |  **377** | **74%** |           |


## Setup coverage badge

Below are examples of the badges you can use in your main branch `README` file.

### Direct image

[![Coverage badge](https://raw.githubusercontent.com/jvlab/rs-software/python-coverage-comment-action-data/badge.svg)](https://htmlpreview.github.io/?https://github.com/jvlab/rs-software/blob/python-coverage-comment-action-data/htmlcov/index.html)

This is the one to use if your repository is private or if you don't want to customize anything.

### [Shields.io](https://shields.io) Json Endpoint

[![Coverage badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/jvlab/rs-software/python-coverage-comment-action-data/endpoint.json)](https://htmlpreview.github.io/?https://github.com/jvlab/rs-software/blob/python-coverage-comment-action-data/htmlcov/index.html)

Using this one will allow you to [customize](https://shields.io/endpoint) the look of your badge.
It won't work with private repositories. It won't be refreshed more than once per five minutes.

### [Shields.io](https://shields.io) Dynamic Badge

[![Coverage badge](https://img.shields.io/badge/dynamic/json?color=brightgreen&label=coverage&query=%24.message&url=https%3A%2F%2Fraw.githubusercontent.com%2Fjvlab%2Frs-software%2Fpython-coverage-comment-action-data%2Fendpoint.json)](https://htmlpreview.github.io/?https://github.com/jvlab/rs-software/blob/python-coverage-comment-action-data/htmlcov/index.html)

This one will always be the same color. It won't work for private repos. I'm not even sure why we included it.

## What is that?

This branch is part of the
[python-coverage-comment-action](https://github.com/marketplace/actions/python-coverage-comment)
GitHub Action. All the files in this branch are automatically generated and may be
overwritten at any moment.