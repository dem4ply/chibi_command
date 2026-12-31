from unittest import TestCase
from chibi_command.centos import Iptables
from chibi_command.unittests import patch_output

output_empty = """
Chain INPUT (policy ACCEPT 0 packets, 0 bytes)
num     pkts      bytes target     prot opt in     out     source   destination

Chain FORWARD (policy ACCEPT 0 packets, 0 bytes)
num      pkts      bytes target     prot opt in     out     source  destination

Chain OUTPUT (policy ACCEPT 0 packets, 0 bytes)
num      pkts      bytes target     prot opt in     out     source  destination
"""

output_rules = """
Chain INPUT (policy DROP 5 packets, 300 bytes)
num   pkts  bytes target  prot opt in   out source      destination
1       10    600 ACCEPT  tcp  --  eth0 *   0.0.0.0/0   0.0.0.0/0    tcp dpt:22
2        0      0         all  --  *    *   10.0.0.0/8  0.0.0.0/0

Chain DOCKER (1 references)
num   pkts  bytes target  prot opt in   out  source       destination
"""


output_port_forward = """
Chain PREROUTING (policy ACCEPT 10 packets, 600 bytes)
num  pkts  bytes target     prot opt in   out   source     destination
1       4    240 DNAT       tcp  --  eth0 *     0.0.0.0/0  0.0.0.0/0    tcp dpt:8080 to:192.168.1.10:80
2       0      0 REDIRECT   tcp  --  eth0 *     0.0.0.0/0  0.0.0.0/0    tcp dpt:80 redir ports 3128

Chain POSTROUTING (policy ACCEPT 0 packets, 0 bytes)
num  pkts  bytes target     prot opt in   out   source          destination
1       4    240 MASQUERADE all  --  *    eth1  192.168.1.0/24  0.0.0.0/0
"""  # noqa


class Test_iptables( TestCase ):
    @patch_output( output=output_empty )
    def test_list_table_should_work( self, popen ):
        command = Iptables.list()
        result = command.run()
        self.assertTrue( result.result )
        self.assertIsInstance( result.result, dict )


class Test_iptables_list_result( TestCase ):
    @patch_output( output=output_empty )
    def test_empty_chains( self, popen ):
        result = Iptables.list().run().result
        self.assertEqual(
            [ 'INPUT', 'FORWARD', 'OUTPUT' ], list( result ) )
        for chain in result.values():
            self.assertEqual( [], chain.rules )
            self.assertEqual( chain.ACCEPT[ 'bytes' ], 0 )
            self.assertEqual( chain.ACCEPT.packets, 0 )

    @patch_output( output=output_rules )
    def test_policy_counters( self, popen ):
        chain = Iptables.list().run().result.INPUT
        self.assertEqual( chain.DROP[ 'bytes' ], 300 )
        self.assertEqual( chain.DROP.packets, 5 )

    @patch_output( output=output_rules )
    def test_rule( self, popen ):
        rule = Iptables.list().run().result.INPUT.rules[0]
        self.assertEqual( rule.num, 1 )
        self.assertEqual( rule.pkts, 10 )
        self.assertEqual( rule[ 'bytes' ], 600 )
        self.assertEqual( rule.target, 'ACCEPT' )
        self.assertEqual( rule[ 'in' ], 'eth0' )
        self.assertEqual( rule.extra.raw, 'tcp dpt:22' )
        self.assertEqual( rule.extra.dport, '22' )
        self.assertEqual( rule.extra.protocol, 'tcp' )

    @patch_output( output=output_rules )
    def test_rule_without_target( self, popen ):
        rule = Iptables.list().run().result.INPUT.rules[1]
        self.assertIsNone( rule.target )
        self.assertEqual( rule.source, '10.0.0.0/8' )
        self.assertEqual( rule.extra.raw, '' )

    @patch_output( output=output_rules )
    def test_user_chain( self, popen ):
        chain = Iptables.list().run().result.DOCKER
        self.assertEqual( chain.references, 1 )
        self.assertEqual( chain.rules, [] )


class Test_iptables_port_forward( TestCase ):
    @patch_output( output=output_port_forward )
    def test_dnat( self, popen ):
        result = Iptables.list().table( 'nat' ).run().result
        rule = result.PREROUTING.rules[0]
        self.assertEqual( rule.target, 'DNAT' )
        self.assertEqual( rule.protocol, 'tcp' )
        self.assertEqual( rule[ 'in' ], 'eth0' )
        self.assertEqual( rule.extra.raw, 'tcp dpt:8080 to:192.168.1.10:80' )
        self.assertEqual( rule.extra.dport, '8080' )
        self.assertEqual( rule.extra.protocol, 'tcp' )
        self.assertEqual( rule.extra.to.host, '192.168.1.10' )
        self.assertEqual( rule.extra.to.port, '80' )

    @patch_output( output=output_port_forward )
    def test_redirect( self, popen ):
        result = Iptables.list().table( 'nat' ).run().result
        rule = result.PREROUTING.rules[1]
        self.assertEqual( rule.target, 'REDIRECT' )
        self.assertEqual( rule.extra.raw, 'tcp dpt:80 redir ports 3128' )
        self.assertEqual( rule.extra.dport, '80' )
        self.assertEqual( rule.extra.protocol, 'tcp' )
        self.assertEqual( rule.extra.redir_ports, '3128' )

    @patch_output( output=output_port_forward )
    def test_masquerade( self, popen ):
        result = Iptables.list().table( 'nat' ).run().result
        rule = result.POSTROUTING.rules[0]
        self.assertEqual( rule.target, 'MASQUERADE' )
        self.assertEqual( rule.out, 'eth1' )
        self.assertEqual( rule.source, '192.168.1.0/24' )
        self.assertEqual( rule.extra.raw, '' )
