# Project license and third-party materials

No project license has been selected. Apache-2.0 is recommended for original project code if the owner wants explicit patent terms. MIT is a shorter permissive alternative. Select and approve the scope before exposing the repo, then publish the exact license text and applicable notices. This inventory records package metadata and upstream references.

| Components | License / distribution boundary |
| --- | --- |
| Python, pandas, Streamlit, Plotly | Python PSF terms; pandas BSD-3-Clause; Streamlit Apache-2.0; Plotly MIT. Dependencies are installed separately. |
| pypdf, ReportLab, python-pptx | pypdf BSD-3-Clause, ReportLab BSD release license, python-pptx MIT. Templates and sample documents in this repository are project-generated. |
| SQLite, Starlette, Uvicorn | SQLite upstream is public domain. Starlette and Uvicorn BSD-3-Clause. |
| Qwen2.5-1.5B-Instruct, GGUF distribution, llama.cpp | Official Qwen model card lists Apache-2.0 for the instruct weights. Review the separate actual GGUF distribution card and model terms before redistributing weights. llama.cpp uses MIT. The release contains neither the runtime binary nor weights. [Model](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) · [llama.cpp](https://github.com/ggml-org/llama.cpp) |
| Issuer materials | Official filing bodies, third-party logos, product images and raw downloads are excluded. Only selected cited passages needed for reproducible evidence and audit, and factual financial figures, remain. Issuers retain their rights. The project-code license will not grant rights in their materials. Remove or shorten excerpts if permission or applicability is uncertain before publication. |

The installed dependency inventory includes Mozilla Public License metadata for certifi, common permissive dependencies, and mixed license metadata for NumPy and Pillow. Inspect wheel notices if distributing installed dependencies or binaries. The released project does not vendor those assets. The local Windows lock and platform-specific installations may differ. [Linux environment inventory](dependency-licenses.tsv) · [Official files and excerpt scope](../../DATA_SOURCES.md)

The v1 PDF exports embed subsets of the Bitstream Vera fonts supplied by ReportLab. These subsets support offline rendering. The fonts and their license originate in the ReportLab distribution. [Bitstream Vera license notice](BITSTREAM_VERA_NOTICE.txt)
