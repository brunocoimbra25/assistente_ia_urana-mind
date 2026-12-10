"""API local de exemplo; os dados municipais ainda estão pendentes."""

from fastapi import APIRouter, FastAPI

router = APIRouter()


@router.get("/api/v1/temas")
def listar_temas() -> dict:
    """Retorna categorias de teste sem afirmar fatos sobre a cidade."""
    return {
        "itens": [
            {"tema": "guarana", "status": "A PREENCHER", "fonte": None},
            {"tema": "festividades", "status": "A PREENCHER", "fonte": None},
            {"tema": "servicos_municipais", "status": "revisar fonte oficial", "fonte": None},
        ],
        "aviso": "Dados de demonstração. Não são informação municipal confirmada.",
    }


app = FastAPI(title="API simulada de Maués", version="0.1.0")
app.include_router(router)
