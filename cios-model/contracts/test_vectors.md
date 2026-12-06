## ERC-20 Contract Test Vectors

These test vectors are designed to validate the AI lang type checker on ERC-20 contract templates.

- **Test Vector 1: Basic ERC-20 Contract**
  ```solidity
  contract ERC20Token {
      string public name = "MyToken";
      string public symbol = "MTK";
      uint8 public decimals = 18;
      uint256 public totalSupply = 1000000000 * 10 ** uint256(decimals);
      mapping (address => uint256) public balanceOf;
      mapping (address => mapping (address => uint256)) public allowance;

      constructor() {
          balanceOf[msg.sender] = totalSupply;
      }

      function transfer(address _to, uint256 _value) public {
          require(balanceOf[msg.sender] >= _value, "Insufficient balance");
          balanceOf[msg.sender] -= _value;
          balanceOf[_to] += _value;
      }
  }
  ```

- **Test Vector 2: ERC-20 Contract with TransferFrom**
  ```solidity
  // Additional code for TransferFrom function would go here
  ```
