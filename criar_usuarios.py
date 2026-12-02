from getpass import getpass

import bcrypt

from conexao_banco import conectar_banco


def cadastrar_usuario(cursor, usuario, senha, perfil):
    senha_hash = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    cursor.execute(
        "INSERT INTO usuarios (usuario, senha_hash, perfil, status) VALUES (%s, %s, %s, 1)",
        (usuario, senha_hash, perfil),
    )


def main():
    print("Cadastro inicial seguro de usuário do supervisório")
    usuario = input("Usuário: ").strip()
    perfil = input("Perfil (admin/operador/engenheiro): ").strip().lower()
    if not usuario or perfil not in {"admin", "operador", "engenheiro"}:
        raise SystemExit("Usuário ou perfil inválido.")
    senha = getpass("Senha (mínimo 12 caracteres): ")
    confirmacao = getpass("Confirme a senha: ")
    if len(senha) < 12 or senha != confirmacao:
        raise SystemExit("A senha deve ter ao menos 12 caracteres e as confirmações devem coincidir.")

    conexao = conectar_banco()
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT 1 FROM usuarios WHERE usuario = %s", (usuario,))
        if cursor.fetchone():
            raise SystemExit("Esse usuário já existe; nenhum registro foi alterado.")
        cadastrar_usuario(cursor, usuario, senha, perfil)
        conexao.commit()
        print("Usuário cadastrado com sucesso.")
    except Exception:
        conexao.rollback()
        raise
    finally:
        cursor.close()
        conexao.close()


if __name__ == "__main__":
    main()
