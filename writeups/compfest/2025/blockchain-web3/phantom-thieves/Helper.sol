// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./Fortress.sol";
import "./Vault.sol";
import "./PhantomCoin.sol";

contract Helper {
    Fortress public fortress;
    PhantomCoin public token;
    Vault public vault;
    address public owner;

    constructor(
        address _fortress,
        address _token,
        address _vault,
        address _owner
    ) {
        fortress = Fortress(_fortress);
        token = PhantomCoin(_token);
        vault = Vault(_vault);
        owner = _owner;
    }

    function setup() external payable {
        // Buy a tiny amount of PHTM
        token.buyTokens{value: msg.value}();

        // Approve the Vault
        token.approve(address(vault), msg.value);

        // Deposit minimal amount to Vault
        vault.deposit(1);
    }

    function triggerNoShares() external {
        fortress.openVault();
    }
}
