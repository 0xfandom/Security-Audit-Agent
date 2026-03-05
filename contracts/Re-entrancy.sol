// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract VulnerableVault {
    mapping(address => uint256) public balances;
    address public owner;

    constructor() {
        owner = msg.sender;
    }

    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    // BUG 1: Reentrancy — sends ETH before zeroing balance
    function withdraw() external {
        uint256 amount = balances[msg.sender];
        (bool success,) = msg.sender.call{value: amount}("");
        require(success);
        balances[msg.sender] = 0;  // state update AFTER external call
    }

    // BUG 2: Anyone can drain to any address
    function emergencyWithdraw(address to) external {
        payable(to).transfer(address(this).balance);
    }

    // BUG 3: tx.origin auth — vulnerable to phishing
    function adminAction() external {
        require(tx.origin == owner, "not owner");
        // sensitive logic
    }
}