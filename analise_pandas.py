import pandas as pd
import json
from datetime import datetime

LIMITE_SUSPEITO = 10000.00
ARQUIVO_CSV = 'transacoes.csv'
ARQUIVO_JSON = 'relatorio.json'


def ler_transacoes(caminho: str) -> pd.DataFrame:
    try:
        df = pd.read_csv(caminho, dtype=str)
        return df
    except FileNotFoundError:
        print(f'[ERRO] Arquivo não encontrado: {caminho}')
        return pd.DataFrame()
    except Exception as e:
        print(f'[ERRO] Falha ao ler o arquivo: {e}')
        return pd.DataFrame()


def validar_transacoes(df: pd.DataFrame) -> pd.DataFrame:
    total_lidas = len(df)

    # Strip em todos os campos de texto
    for col in ['id', 'cliente_id', 'tipo', 'descricao', 'categoria']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Valida id: não vazio e numérico
    df = df[df['id'].notna() & df['id'].str.isdigit()]

    # Valida cliente_id: não vazio
    df = df[df['cliente_id'].str.len() > 0]

    # Valida tipo
    df = df[df['tipo'].isin(['credito', 'debito'])]

    # Valida data
    df['data'] = pd.to_datetime(df['data'].str.strip(), format='%Y-%m-%d', errors='coerce')
    df = df.dropna(subset=['data'])

    # Valida valor
    df['valor'] = pd.to_numeric(df['valor'], errors='coerce')
    df = df.dropna(subset=['valor'])
    df = df[df['valor'] > 0]

    return df, total_lidas


def gerar_relatorio(df: pd.DataFrame) -> dict:
    df['mes'] = df['data'].dt.to_period('M').astype(str)

    credito   = df[df['tipo'] == 'credito'].groupby('mes')['valor'].sum()
    debito    = df[df['tipo'] == 'debito'].groupby('mes')['valor'].sum()
    quantidade = df.groupby('mes')['valor'].count()
    media     = df.groupby('mes')['valor'].mean()
    maior     = df.groupby('mes')['valor'].max()
    menor     = df.groupby('mes')['valor'].min()

    suspeitas_df = df[df['valor'] >= LIMITE_SUSPEITO]

    relatorio = {}
    for mes in sorted(df['mes'].unique()):
        sus = suspeitas_df[suspeitas_df['mes'] == mes]
        relatorio[mes] = {
            'quantidade': int(quantidade.get(mes, 0)),
            'total_credito': round(float(credito.get(mes, 0)), 2),
            'total_debito': round(float(debito.get(mes, 0)), 2),
            'saldo': round(float(credito.get(mes, 0)) - float(debito.get(mes, 0)), 2),
            'media': round(float(media.get(mes, 0)), 2),
            'maior_valor': float(maior.get(mes, 0)),
            'menor_valor': float(menor.get(mes, 0)),
            'transacoes_suspeitas': sus[['id', 'cliente_id', 'data', 'valor']].to_dict(orient='records'),
        }

    return relatorio


def exibir_relatorio(relatorio: dict, total_lidas: int, total_validas: int, df: pd.DataFrame) -> None:
    sep = '=' * 55
    print(sep)
    print('       RELATÓRIO FINANCEIRO — CLEARBANK')
    print(sep)
    print(f'  Total de linhas lidas : {total_lidas}')
    print(f'  Linhas válidas        : {total_validas}')
    print(f'  Linhas inválidas      : {total_lidas - total_validas}')

    if relatorio:
        meses = list(relatorio.keys())
        print(f'  Período analisado     : {meses[0]}  →  {meses[-1]}')

    if not df.empty:
        data_mais_antiga  = df['data'].min()
        data_mais_recente = df['data'].max()
        dias_entre = (data_mais_recente - data_mais_antiga).days
        print(f'  Transação mais antiga : {data_mais_antiga.strftime("%Y-%m-%d")}')
        print(f'  Transação mais recente: {data_mais_recente.strftime("%Y-%m-%d")}')
        print(f'  Dias entre elas       : {dias_entre} dias')

    print(sep)

    for mes, dados in relatorio.items():
        print(f'\n  Mês: {mes}')
        print(f'  {"-" * 35}')
        print(f'  Transações      : {dados["quantidade"]}')
        print(f'  Total Crédito   : R$ {dados["total_credito"]:>10.2f}')
        print(f'  Total Débito    : R$ {dados["total_debito"]:>10.2f}')
        print(f'  Saldo           : R$ {dados["saldo"]:>10.2f}')
        print(f'  Média           : R$ {dados["media"]:>10.2f}')
        print(f'  Maior valor     : R$ {dados["maior_valor"]:>10.2f}')
        print(f'  Menor valor     : R$ {dados["menor_valor"]:>10.2f}')

        print(f'\n  ===== TRANSAÇÕES SUSPEITAS =====')
        if dados['transacoes_suspeitas']:
            for s in dados['transacoes_suspeitas']:
                valor_fmt = f'{s["valor"]:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
                data_fmt = pd.Timestamp(s['data']).strftime('%Y-%m-%d')
                print(f'  ID: {s["id"]} | Cliente: {s["cliente_id"]} | Data: {data_fmt} | Valor: R$ {valor_fmt}')
        else:
            print('  Nenhuma transação suspeita encontrada.')

    print(f'\n{sep}')


def salvar_json(relatorio: dict, caminho: str, total_lidas: int, total_validas: int) -> None:
    def encoder(obj):
        if isinstance(obj, (datetime, pd.Timestamp)):
            return pd.Timestamp(obj).strftime('%Y-%m-%d')
        raise TypeError(f'Tipo não serializável: {type(obj)}')

    todas_suspeitas = []
    resumo_mensal = {}

    for mes, dados in relatorio.items():
        todas_suspeitas.extend(dados['transacoes_suspeitas'])
        resumo_mensal[mes] = {k: v for k, v in dados.items() if k != 'transacoes_suspeitas'}

    saida = {
        'gerado_em': datetime.today().strftime('%Y-%m-%d'),
        'total_transacoes_validas': total_validas,
        'total_transacoes_invalidas': total_lidas - total_validas,
        'resumo_mensal': resumo_mensal,
        'transacoes_suspeitas': todas_suspeitas,
    }

    try:
        with open(caminho, 'w', encoding='utf-8') as f:
            json.dump(saida, f, ensure_ascii=False, indent=2, default=encoder)
        print(f'\n  Relatório exportado → {caminho}')
    except OSError as e:
        print(f'[ERRO] Não foi possível salvar {caminho}: {e}')


if __name__ == '__main__':
    df_bruto = ler_transacoes(ARQUIVO_CSV)

    if not df_bruto.empty:
        df_valido, total_lidas = validar_transacoes(df_bruto)
        relatorio = gerar_relatorio(df_valido)
        exibir_relatorio(relatorio, total_lidas, len(df_valido), df_valido)
        salvar_json(relatorio, ARQUIVO_JSON, total_lidas, len(df_valido))
