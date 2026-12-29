from chibi_command import Command


__all__ = [ 'Su' ]


class Su( Command ):
    command = 'su'
    captive = False

    @classmethod
    def user( cls, user ):
        return cls( user, '-c' )
