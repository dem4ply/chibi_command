from chibi_command import Command, Command_result
from chibi_hybrid.chibi_hybrid import Chibi_hybrid

from iptables_parser import Iptables_parser


__all__ = [ 'Iptables' ]


list_args = ( '-n', '-v', '-x', '--line-numbers' )


class Iptables_result( Command_result ):
    def parse_result( self ):
        self.result = Iptables_parser().parse( self.result )


class Iptables( Command ):
    command = 'iptables'
    captive = True
    result_class = Iptables_result

    @Chibi_hybrid
    def list_rules( cls, chain=None ):
        chain_args = ( chain, ) if chain else ()
        return cls( '-L', *chain_args, *list_args )

    @list_rules.instancemethod
    def list_rules( self, chain=None ):
        chain_args = ( chain, ) if chain else ()
        self.add_args( '-L', *chain_args, *list_args )
        return self
