from io import BytesIO

from fastapi.testclient import TestClient
from openpyxl import load_workbook
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.reports import excel
from app.services.reports import Report
from scripts.seed import seed


def test_demo_exports_and_scope(client: TestClient, session: Session) -> None:
    seed(session, "synthetic")
    root = "/api/v1/demo/datasets"
    dataset = client.get(root).json()["items"][0]
    path = root + "/" + dataset["id"]
    assert client.get(path + "/overview").status_code == 200
    assert client.post(path + "/scenarios", json={"name": "Write"}).status_code == 405
    assert client.post(path + "/categories", json={}).status_code in (404, 405)
    assert client.post(path + "/scenarios/simulate", json={}).status_code == 200
    assert client.get(path.replace("/demo", "") + "/report").status_code == 401
    report = client.get(path + "/report").json()
    assert report["sections"]["Quality"][0][1] == dataset["row_count"]
    assert "naive" in str(report["sections"]["Forecast"])
    pdf = client.get(path + "/report.pdf?sections=Quality").content
    content = " ".join(page.extract_text() for page in PdfReader(BytesIO(pdf)).pages)
    assert "Limitations" in content and "Quality" in content and "MASE" not in content
    xlsx = client.get(path + "/report.xlsx?sections=Risk").content
    book = load_workbook(BytesIO(xlsx))
    assert book.sheetnames == ["Risk", "Limitations"]
    assert book["Risk"]["A7"].value == report["sections"]["Risk"][3][0]
    assert (
        client.post(
            "/api/v1/auth/register",
            json={"email": "reports@example.com", "password": "synthetic-password"},
        ).status_code
        == 201
    )
    private = client.post("/api/v1/datasets/synthetic").json()["id"]
    assert client.get(root + "/" + private + "/report.pdf").status_code == 404
    private_path = "/api/v1/datasets/" + private
    assert client.get(private_path + "/report?sections=Quality").status_code == 200
    assert client.get(private_path + "/report?sections=Unknown").status_code == 422


def test_only_trusted_formulas() -> None:
    report = Report(
        title="=unsafe",
        subtitle="Synthetic",
        sections={
            "Scenarios": [["=input", 15, 10, 5, "{}"]],
            "Limitations": [["No guaranteed outcomes"]],
        },
    )
    sheet = load_workbook(BytesIO(excel.render(report)))["Scenarios"]
    assert sheet["A1"].data_type == sheet["A4"].data_type == "s"
    assert sheet["D4"].value == "=ROUND(B4-C4,2)"
