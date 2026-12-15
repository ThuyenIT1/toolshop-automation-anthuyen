Feature: Shopping cart line total calculation
  As a customer shopping on Toolshop
  I want to add products with specific quantities to my cart
  So that the cart accurately calculates the line total for each item

  Scenario Outline: Cart calculates line total based on product quantity
    Given I am on the Toolshop home page
    When I open the product "<product_name>"
    And I add <quantity> items to the cart
    And I navigate to the shopping cart
    Then the cart should display "<product_name>" with line total matching <quantity> times the unit price

    Examples:
      | product_name       | quantity |
      | Combination Pliers | 2        |
      | Bolt Cutters       | 3        |