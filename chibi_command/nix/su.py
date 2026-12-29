from chibi_command import Command


__all__ = [ 'Su' ]


class Su( Command ):
    """
    Examples
    --------
    >>>command = Yay.install( 'python-chibi-command' )
    >>>preview = Su.user( 'chibi' ).preview( command )
    >>>assert preview == 'su chibi -c yay -S python-chibi-command'
    >>>Su.user( 'chibi' ).run( command )
    """
    command = 'su'
    captive = False

    @classmethod
    def user( cls, user ):
        return cls( user, '-c' )
