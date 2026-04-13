// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title DePIN_Manager
 * @dev Smart contract for managing Trust Score and Staking logic for DePIN nodes
 * This contract simulates the trust scoring and staking mechanisms for decentralized physical infrastructure networks
 */
contract DePIN_Manager {
    
    // Mapping to store trust scores for each node address
    mapping(address => uint256) public trustScore;
    
    // Mapping to store staked token balances for each node address
    mapping(address => uint256) public stakedBalances;
    
    // Events for transparency and off-chain monitoring
    event TaskCompleted(address indexed node, uint256 newTrustScore);
    event TokensStaked(address indexed staker, uint256 amount);
    event TokensSlashed(address indexed node, uint256 slashedAmount);
    
    /**
     * @dev Complete a test task and increment the node's trust score
     * @param _node The address of the node that completed the task
     */
    function completeTestTask(address _node) external {
        // Increment trust score by 1 for completing a test task
        trustScore[_node] += 1;
        
        // Emit event for transparency
        emit TaskCompleted(_node, trustScore[_node]);
    }
    
    /**
     * @dev Stake tokens in the contract
     * Requires a minimum trust score of 5 to be able to stake
     */
    function stakeTokens() external payable {
        // Check if the sender has sufficient trust score (minimum 5)
        require(trustScore[msg.sender] >= 5, "Trust score too low to stake");
        
        // Check if the sender sent any tokens to stake
        require(msg.value > 0, "Must send tokens to stake");
        
        // Add the sent amount to the sender's staked balance
        stakedBalances[msg.sender] += msg.value;
        
        // Emit event for transparency
        emit TokensStaked(msg.sender, msg.value);
    }
    
    /**
     * @dev Slash (penalize) a node's staked tokens to zero
     * This function simulates penalties for bad compute or malicious behavior
     * @param _node The address of the node to be penalized
     */
    function slashTokens(address _node) external {
        // Store the amount to be slashed for the event
        uint256 slashedAmount = stakedBalances[_node];
        
        // Set the node's staked balance to zero (full slash)
        stakedBalances[_node] = 0;
        
        // Emit event for transparency
        emit TokensSlashed(_node, slashedAmount);
    }
    
    /**
     * @dev Get the current trust score of a node
     * @param _node The address to query
     * @return The trust score of the specified node
     */
    function getTrustScore(address _node) external view returns (uint256) {
        return trustScore[_node];
    }
    
    /**
     * @dev Get the current staked balance of a node
     * @param _node The address to query
     * @return The staked balance of the specified node
     */
    function getStakedBalance(address _node) external view returns (uint256) {
        return stakedBalances[_node];
    }
}
