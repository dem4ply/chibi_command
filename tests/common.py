from unittest import TestCase
from chibi_command.common import Cp, Ping
from chibi_command.unittests import patch_output


localhost_8_ping = """
PING localhost (::1) 56 bytes de datos
64 bytes desde localhost (::1): icmp_seq=1 ttl=64 tiempo=0.036 ms
64 bytes desde localhost (::1): icmp_seq=2 ttl=64 tiempo=0.021 ms
64 bytes desde localhost (::1): icmp_seq=3 ttl=64 tiempo=0.061 ms
64 bytes desde localhost (::1): icmp_seq=4 ttl=64 tiempo=0.062 ms
64 bytes desde localhost (::1): icmp_seq=5 ttl=64 tiempo=0.057 ms
64 bytes desde localhost (::1): icmp_seq=6 ttl=64 tiempo=0.056 ms
64 bytes desde localhost (::1): icmp_seq=7 ttl=64 tiempo=0.054 ms
64 bytes desde localhost (::1): icmp_seq=8 ttl=64 tiempo=0.052 ms

--- localhost estadísticas ping ---
8 paquetes transmitidos, 8 recibidos, 0% packet loss, time 7165ms
rtt min/avg/max/mdev = 0.035/0.053/0.072/0.011 ms
"""


class Test_cp( TestCase ):
    def test_cp( self ):
        cp = Cp( 'path/one', 'path/two' )
        self.assertEqual( cp.preview(), 'cp -v path/one path/two' )


class Test_ping( TestCase ):
    def test_ping_default( self ):
        result = Ping().preview()
        expected = 'ping -c 8'
        self.assertEqual( result, expected )

    @patch_output( output=localhost_8_ping )
    def test_ping_result_count_be_8( self, popen ):
        result = Ping().run( 'localhost' )
        self.assertEqual( result.count, 8 )

    @patch_output( output=localhost_8_ping )
    def test_ping_received_should_be_int( self, popen ):
        result = Ping().run( 'localhost' )
        self.assertIsInstance( result.received, int )

    @patch_output( output=localhost_8_ping )
    def test_ping_should_have_all_pings( self, popen ):
        result = Ping().run( 'localhost' )
        self.assertIsInstance( result.pings, list )
        self.assertTrue( result.pings )

    @patch_output( output=localhost_8_ping )
    def test_result_should_be_converted_to_str( self, popen ):
        result = Ping().run( 'localhost' )
        self.assertTrue( str( result ) )
        self.assertTrue( str( result.result ) )
