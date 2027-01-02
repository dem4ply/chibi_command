import re
from chibi_atlas import Chibi_atlas
from chibi.snippet.iter import chunk_each
from chibi_hybrid.chibi_hybrid import Chibi_hybrid
from chibi_command import Command, Command_result


__all__ = [ 'Iptables', 'Firewall_cmd' ]

chain_pattern = re.compile(
    r"^Chain (?P<name>\S+) \("
    r"(?:policy (?P<policy>\S+)"
    r"(?: (?P<packets>\d+[KMGT]?) packets, "
    r"(?P<bytes>\d+[KMGT]?) bytes)?"
    r"|(?P<references>\d+) references)\)$"
)

extra_comment_pattern = re.compile( r"/\* (.*?) \*/" )
extra_log_prefix_pattern = re.compile( r'prefix [`"](.*?)["\']' )

extra_value_patterns = {
    'protocol': r"(tcp|udp)(?!\S)",
    'dport': r"dpts?:(\S+)",
    'sport': r"spts?:(\S+)",
    'to': r"to:(\S+)",
    'redir_ports': r"redir ports (\S+)",
    'reject_with': r"reject-with (\S+)",
    'icmp_type': r"icmptype (\d+)",
}

extra_list_patterns = {
    'state': r"(?<!\S)state (\S+)",
    'ctstate': r"ctstate (\S+)",
}


class Iptables_list_result( Command_result ):
    def parse_result( self ):
        result = Chibi_atlas()
        lines = self.result.splitlines()
        lines = map( str.strip, lines )
        lines = filter( bool, lines )
        lines = list( lines )
        c = chunk_each( lines, lambda x: x.startswith( "Chain " ) )
        for chunk in c:
            match = chain_pattern.match( chunk[0] )
            chain = Chibi_atlas()
            name = match[ "name" ]
            result[ name ] = chain
            if match[ 'policy' ]:
                policy = match[ "policy" ]
                bits = int( match[ "bytes" ] )
                packets = int( match[ "packets" ] )
                chain[ policy ] = Chibi_atlas(
                    {
                        "bytes": bits,
                        "packets": packets,
                    }
                )
            else:
                chain[ "references" ] = int( match[ "references" ] )

            columns = chunk[1].split()
            chain[ "rules" ] = [
                self.parse_rule( line, columns ) for line in chunk[2:] ]
            result[ match[ "name" ] ] = chain
        self.result = result

    def parse_rule( self, line, columns ):
        tokens = line.split()
        opt = columns.index( "opt" )
        # regla sin target: la columna viene vacía
        if len( tokens ) <= opt or tokens[ opt ] not in ( "--", "-f", "!f" ):
            tokens.insert( columns.index( "target" ), None )
        rule = Chibi_atlas( dict( zip( columns, tokens ) ) )
        for key in ( "num", "pkts", "bytes" ):
            rule[ key ] = int( rule[ key ] )
        extra = " ".join( tokens[ len( columns ): ] )
        rule.extra = self.parse_extra( extra )
        if 'prot' in rule:
            rule.protocol = rule.pop( 'prot' )

        return rule

    def parse_extra( self, raw ):
        result = Chibi_atlas( { 'raw': raw } )
        text = raw
        comments = (
            ( 'comment', extra_comment_pattern ),
            ( 'log_prefix', extra_log_prefix_pattern ),
        )
        for key, pattern in comments:
            match = pattern.search( text )
            if match:
                result[ key ] = match[1]
                text = text[ :match.start() ] + text[ match.end(): ]

        for key, pattern in extra_value_patterns.items():
            match = re.search( r"(?<!\S)" + pattern, text )
            if match:
                result[ key ] = match[1]

        for key, pattern in extra_list_patterns.items():
            match = re.search( pattern, text )
            if match:
                result[ key ] = match[1].split( ',' )
        if 'to' in result:
            host, trash, port = result.to.partition( ':' )
            result.to = Chibi_atlas( { 'host': host } )
            if port:
                result.to.port = port
        return result


class Iptables( Command ):
    command = "iptables"
    kw_format = "--{key} {value}"

    @Chibi_hybrid
    def table( cls, table ):
        return cls( table=table )

    @table.instancemethod
    def table( self, table ):
        self.add_args( table=table )
        return self

    @Chibi_hybrid
    def append( cls, chain ):
        return cls( append=chain )

    @append.instancemethod
    def append( self, chain ):
        self.add_args( append=chain )
        return self

    @Chibi_hybrid
    def list( cls, chain=None ):
        if chain:
            result = cls(
                '--list', chain, result_class=Iptables_list_result,
                captive=True )
        else:
            result = cls(
                '--list', result_class=Iptables_list_result,
                captive=True )
        result.numeric().line_numbers().verbose().exact()
        return result

    @list.instancemethod
    def list( self, chain, ):
        if chain:
            self.add_args( '--list', chain, )
        else:
            self.add_args( '--list', )
        return self

    @Chibi_hybrid
    def delete( cls, chain=None, rule=None ):
        command = cls( '--delete', )
        if chain:
            command.add_args( chain )
        if rule:
            command.add_args( rule )
        return command

    @delete.instancemethod
    def delete( self, chain=None, rule=None ):
        self.add_args( '--delete', )
        if chain:
            self.add_args( chain )
        if rule:
            self.add_args( rule )
        return self

    @Chibi_hybrid
    def line_numbers( cls ):
        return cls( '--line-numbers' )

    @line_numbers.instancemethod
    def line_numbers( self ):
        self.add_args( '--line-numbers' )
        return self

    @Chibi_hybrid
    def numeric( cls ):
        return cls( '--numeric' )

    @numeric.instancemethod
    def numeric( self ):
        self.add_args( '--numeric' )
        return self

    @Chibi_hybrid
    def verbose( cls ):
        return cls( '--verbose' )

    @verbose.instancemethod
    def verbose( self ):
        self.add_args( '--verbose' )
        return self

    @Chibi_hybrid
    def exact( cls ):
        return cls( '--exact' )

    @exact.instancemethod
    def exact( self ):
        self.add_args( '--exact' )
        return self

    @Chibi_hybrid
    def comment( cls, text ):
        return cls().comment( text )

    @comment.instancemethod
    def comment( self, text ):
        self.add_args( '--match', 'comment', '--comment', text )
        return self

    @Chibi_hybrid
    def protocol( cls, protocol ):
        return cls( protocol=protocol )

    @protocol.instancemethod
    def protocol( self, protocol ):
        self.add_args( protocol=protocol )
        return self

    @Chibi_hybrid
    def in_interface( cls, interface ):
        return cls( **{ 'in-interface': interface } )

    @in_interface.instancemethod
    def in_interface( self, interface ):
        kw = { 'in-interface': interface }
        self.add_args( **kw )
        return self

    @Chibi_hybrid
    def destination_port( cls, port ):
        return cls( **{ 'destination-port': port } )

    @destination_port.instancemethod
    def destination_port( self, port ):
        kw = { 'destination-port': port }
        self.add_args( **kw )
        return self

    @Chibi_hybrid
    def jump( cls, target ):
        return cls( jump=target )

    @jump.instancemethod
    def jump( self, target ):
        self.add_args( jump=target )
        return self

    @Chibi_hybrid
    def to_destination( cls, ip, port=None ):
        if port is not None:
            ip = f"{ip}:{port}"
        return cls( **{ 'to-destination': ip } )

    @to_destination.instancemethod
    def to_destination( self, ip, port=None):
        if port is not None:
            ip = f"{ip}:{port}"

        kw = { 'to-destination': ip }
        self.add_args( **kw )
        return self

    @Chibi_hybrid
    def destination( cls, ip ):
        return cls( destination=ip )

    @destination.instancemethod
    def destination( self, ip ):
        self.add_args( destination=ip )
        return self

    @Chibi_hybrid
    def source( cls, source ):
        return cls( source=source )

    @source.instancemethod
    def source( self, source ):
        self.add_args( source=source )
        return self


class Firewall_cmd( Command ):
    command = "firewall-cmd"

    @classmethod
    def reload( cls ):
        """
        """
        result = cls( '--reload' )()
        return result

    @classmethod
    def add_port( cls, ports, kind='tcp', permanent=True ):
        """
        agrega un puerto usando firewall-cmd

        Parameters
        ==========
        ports: str
            formato de puertos puede ser el numero o un rango
            25672, 5671-5672
        kind: str
            tipo del puerto tcp o udp
        permanent: bool
        """
        if not permanent:
            raise NotImplementedError
        else:
            permanent = '--permanent'
        return cls( permanent, "--add-port={}/{}".format( ports, kind ) )

    @classmethod
    def add_service( cls, service, permanent=True ):
        """
        agrega un servicio usando firewall-cmd

        Parameters
        ==========
        service: str
            nombre del servicio http, https
        permanent: bool
        """
        if not permanent:
            raise NotImplementedError
        else:
            permanent = '--permanent'
        return cls( permanent, "--add-service={}".format( service ) )
