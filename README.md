# TES Certificate Generator

Python script using `Pillow` and `ReportLab` to generate participation certificates from `registrations.csv` and `template/certificate_template.png`.

**Try it live in your browser (edit the existing list, upload your own CSV/template, and download PNG or combined PDF):**
[https://kum4rexh.github.io/tes-certificate-generator/](https://kum4rexh.github.io/tes-certificate-generator/)

## What it does
- Skips blank rows and duplicate emails (ignoring extra spaces and uppercase/lowercase differences)
- Shrinks or wraps long names automatically so they stay centered above the name line
- Exports one PNG per person inside `output/certificates/`
- Combines all generated certificates into a single PDF (`output/TES_All_Certificates.pdf`)

## Sample Output

Normal name (`114pt`):

![Normal name certificate](output/certificates/01_Sample_One.png)

Long name (auto-scaled down to `78pt` and centered):

![Long name certificate](output/certificates/06_Harshavardhan_Venkatasubramanian.png)

Combined PDF (25 pages): [output/TES_All_Certificates.pdf](output/TES_All_Certificates.pdf)

## How to run

```bash
pip install -r requirements.txt
python3 create_template.py   # optional, template PNG is already included
python3 generate_certificates.py
```
