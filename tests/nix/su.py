from unittest import TestCase
from chibi_command import Command
from chibi_command.nix import Su
from chibi_command.archlinux.yay import Yay


class Test_su( TestCase ):
    def test_su_with_user_should_work_for_commands( self ):
        command = Yay.install( "python-chibi-command" )
        preview = Su.user( "chibi" ).preview( command )
        expected = "su chibi -c yay -S python-chibi-command"
        self.assertEqual( preview, expected )
