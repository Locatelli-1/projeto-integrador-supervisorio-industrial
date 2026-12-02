from opcua import Client, ua


class Conexao_Opc:
    """Cliente OPC UA utilizado pelo supervisório industrial."""

    def __init__(self, url):
        if not isinstance(url, str) or not url.strip():
            raise ValueError("O endereço do servidor OPC UA não foi informado.")
        self.url = url.strip()

    @staticmethod
    def __validar(node, valor=None):
        if not isinstance(node, str):
            return False
        if not node.startswith("ns=") or ";s=" not in node:
            return False
        if valor is not None and not isinstance(valor, (bool, int, float)):
            return False
        return True

    def __conectar(self):
        cliente = Client(self.url)
        cliente.connect()
        return cliente

    @staticmethod
    def __obter_node(cliente, node):
        return cliente.get_node(node)

    def leitura_valor(self, node):
        if not self.__validar(node):
            return None

        client = self.__conectar()
        try:
            no_leitura = self.__obter_node(client, node)
            return no_leitura.get_value()
        finally:
            client.disconnect()

    def leitura_varios(self, nodes):
        """Lê várias variáveis usando uma única sessão OPC UA."""
        if not isinstance(nodes, (list, tuple)) or not nodes:
            raise ValueError("Informe uma lista não vazia de NodeIds OPC UA.")

        lista_nodes = list(nodes)
        invalidos = [node for node in lista_nodes if not self.__validar(node)]
        if invalidos:
            raise ValueError(f"NodeIds OPC UA inválidos: {invalidos}")

        client = self.__conectar()
        try:
            resultado = {}
            for node_id in lista_nodes:
                try:
                    resultado[node_id] = self.__obter_node(client, node_id).get_value()
                except Exception as erro:
                    raise RuntimeError(
                        f"Falha ao ler a variável OPC UA {node_id}: {erro}"
                    ) from erro
            return resultado
        finally:
            client.disconnect()

    def escrita_bool(self, node, valor):
        if not self.__validar(node, valor) or not isinstance(valor, bool):
            return False

        client = self.__conectar()
        try:
            no_escrita = self.__obter_node(client, node)
            no_escrita.set_value(
                ua.DataValue(
                    ua.Variant(valor, ua.VariantType.Boolean)
                )
            )
            return True
        finally:
            client.disconnect()

    def escrita_float(self, node, valor):
        if (
            not self.__validar(node, valor)
            or isinstance(valor, bool)
            or not isinstance(valor, (int, float))
        ):
            return False

        client = self.__conectar()
        try:
            no_escrita = self.__obter_node(client, node)
            no_escrita.set_value(
                ua.DataValue(
                    ua.Variant(float(valor), ua.VariantType.Float)
                )
            )
            return True
        finally:
            client.disconnect()
