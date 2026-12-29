from chibi_command import Command
from chibi_hybrid import Chibi_hybrid


class Yay( Command ):
    command = 'yay'
    captive = False

    @classmethod
    def sync( cls ):
        return cls( '-Sy' )

    @classmethod
    def upgrade( cls ):
        return cls( '-Syu' )

    @Chibi_hybrid
    def install( cls, *packages ):
        return cls( '-S', *packages )

    @install.instancemethod
    def install( self, *packages ):
        self.add_args( '-S', *packages )
        return self

    @Chibi_hybrid
    def no_confirm( cls ):
        return cls( '--noconfirm' )

    @no_confirm.instancemethod
    def no_confirm( self ):
        self.add_args( '--noconfirm' )
        return self
