# Advanced E-Commerce Analytics Platform - ER Diagram

## Database Schema Overview

### Dimension Tables (Lookup Tables)

```
ship_modes                    customer_segments                countries
┌─────────────┐              ┌─────────────────┐              ┌─────────────┐
│ ship_mode_id│◄─────────────┤ segment_id      │              │ country_id  │◄───────────────┐
│ ship_mode_  │              │ segment_name    │              │ country_name│                │
│ name        │              │ created_at      │              │ created_at  │                │
│ created_at  │              │ updated_at      │              │ updated_at  │                │
│ updated_at  │              └─────────────────┘              └─────────────┘                │
└─────────────┘                                                                               │
         ▲                                                                                    │
         │                                                                                    │
         │                                                                                    │
┌─────────────────────────────────────────────────────────────────────────────────────────────┐│
│                                    REGIONS                                                   ││
│  ┌─────────────┐                                                                             ││
│  │ region_id   │◄───────────────────────────────────────────────────────────────────────────┼─┘│
│  │ region_name │                                                                             │
│  │ created_at  │                                                                             │
│  │ updated_at  │                                                                             │
│  └─────────────┘                                                                             │
│           ▲                                                                                  │
│           │                                                                                  │
│           │                                                                                  │
│  ┌─────────────┐              ┌─────────────┐                                              │
│  │   states    │              │   cities    │                                              │
│  │ ┌─────────┐ │              │ ┌─────────┐ │                                              │
│  │ │state_id │ │◄─────────────┤ │ city_id │ │                                              │
│  │ │state_   │ │              │ │ city_   │ │                                              │
│  │ │name     │ │              │ │ name    │ │                                              │
│  │ │region_id│ │              │ │ state_id│ │                                              │
│  │ │country_ │ │              │ │ postal_ │ │                                              │
│  │ │id       │ │              │ │ code    │ │                                              │
│  │ │created_ │ │              │ │ created_│ │                                              │
│  │ │at       │ │              │ │ at      │ │                                              │
│  │ │updated_ │ │              │ │ updated_│ │                                              │
│  │ │at       │ │              │ │ at      │ │                                              │
│  │ └─────────┘ │              │ └─────────┘ │                                              │
│  └─────────────┘              └─────────────┘                                              │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

### Product Hierarchy

```
product_categories              product_subcategories
┌─────────────────┐            ┌─────────────────────┐
│ category_id     │◄───────────┤ subcategory_id      │
│ category_name   │            │ subcategory_name    │
│ created_at      │            │ category_id         │
│ updated_at      │            │ created_at          │
└─────────────────┘            │ updated_at          │
                                └─────────────────────┘
                                         ▲
                                         │
                                         │
                                ┌─────────────────┐
                                │    products     │
                                │ ┌─────────────┐ │
                                │ │ product_id  │ │
                                │ │ product_    │ │
                                │ │ name        │ │
                                │ │ subcategory_│ │
                                │ │ id          │ │
                                │ │ created_at  │ │
                                │ │ updated_at  │ │
                                │ └─────────────┘ │
                                └─────────────────┘
```

### Fact Tables (Main Data Tables)

```
customers                    orders                    order_items
┌─────────────────┐         ┌─────────────────┐       ┌─────────────────┐
│ customer_id     │◄────────┤ order_id        │◄──────┤ order_item_id   │
│ customer_name   │         │ customer_id     │       │ order_id        │
│ segment_id      │         │ order_date      │       │ product_id      │
│ city_id         │         │ ship_date       │       │ sales           │
│ created_at      │         │ ship_mode_id    │       │ quantity        │
│ updated_at      │         │ created_at      │       │ discount        │
└─────────────────┘         │ updated_at      │       │ profit          │
         ▲                  └─────────────────┘       │ created_at      │
         │                           ▲                 │ updated_at      │
         │                           │                 └─────────────────┘
         │                           │                          ▲
         │                           │                          │
         └───────────────────────────┼──────────────────────────┘
                                     │
                                     │
                              ship_modes
                              ┌─────────────┐
                              │ ship_mode_id│
                              │ ship_mode_  │
                              │ name        │
                              │ created_at  │
                              │ updated_at  │
                              └─────────────┘
```

### Analytics Tables

```
sales_analytics_summary              ml_predictions
┌─────────────────────────────┐      ┌─────────────────────────────┐
│ summary_id                  │      │ prediction_id               │
│ date_key                    │      │ prediction_date             │
│ category_id                 │      │ category_id                 │
│ region_id                   │      │ region_id                   │
│ segment_id                  │      │ predicted_sales             │
│ total_sales                 │      │ confidence_score            │
│ total_quantity              │      │ model_version               │
│ total_profit                │      │ created_at                  │
│ avg_discount                │      └─────────────────────────────┘
│ order_count                 │
│ customer_count              │
│ created_at                  │
│ updated_at                  │
└─────────────────────────────┘
```

### Views for Analytics

```
v_monthly_sales              v_product_performance        v_customer_analytics
┌─────────────────┐          ┌─────────────────┐          ┌─────────────────┐
│ • Monthly sales │          │ • Product perf. │          │ • Customer seg. │
│ • Total profit  │          │ • Sales metrics │          │ • Order history │
│ • Order count   │          │ • Profit margin │          │ • Avg order val │
│ • Customer count│          │ • Order count   │          │ • Last order    │
│ • Profit margin │          └─────────────────┘          └─────────────────┘
└─────────────────┘
```

## Key Relationships

### Primary Relationships:
1. **Orders → Customers** (Many-to-One)
   - `orders.customer_id` → `customers.customer_id`

2. **Order Items → Orders** (Many-to-One)
   - `order_items.order_id` → `orders.order_id`

3. **Order Items → Products** (Many-to-One)
   - `order_items.product_id` → `products.product_id`

4. **Products → Subcategories** (Many-to-One)
   - `products.subcategory_id` → `product_subcategories.subcategory_id`

5. **Subcategories → Categories** (Many-to-One)
   - `product_subcategories.category_id` → `product_categories.category_id`

6. **Customers → Segments** (Many-to-One)
   - `customers.segment_id` → `customer_segments.segment_id`

7. **Customers → Cities** (Many-to-One)
   - `customers.city_id` → `cities.city_id`

8. **Cities → States** (Many-to-One)
   - `cities.state_id` → `states.state_id`

9. **States → Regions** (Many-to-One)
   - `states.region_id` → `regions.region_id`

10. **States → Countries** (Many-to-One)
    - `states.country_id` → `countries.country_id`

11. **Orders → Ship Modes** (Many-to-One)
    - `orders.ship_mode_id` → `ship_modes.ship_mode_id`

### Analytics Relationships:
12. **Sales Summary → Categories** (Many-to-One)
    - `sales_analytics_summary.category_id` → `product_categories.category_id`

13. **Sales Summary → Regions** (Many-to-One)
    - `sales_analytics_summary.region_id` → `regions.region_id`

14. **Sales Summary → Segments** (Many-to-One)
    - `sales_analytics_summary.segment_id` → `customer_segments.segment_id`

15. **ML Predictions → Categories** (Many-to-One)
    - `ml_predictions.category_id` → `product_categories.category_id`

16. **ML Predictions → Regions** (Many-to-One)
    - `ml_predictions.region_id` → `regions.region_id`

## Design Principles Applied:

1. **Normalization (3NF)**: Eliminated redundancy by separating orders and order_items
2. **Star Schema**: Dimension tables around fact tables for analytics
3. **Referential Integrity**: Foreign keys with appropriate constraints
4. **Performance**: Strategic indexing on frequently queried columns
5. **Scalability**: Separate analytics tables for ML and reporting
6. **Audit Trail**: Timestamps and triggers for data tracking
7. **Flexibility**: Views for common analytical queries

# ER Diagram (Textual)

- **orders** (order_id, order_date, customer_id, ...)
- **order_items** (order_item_id, order_id, product_id, sales, profit, quantity)
- **products** (product_id, product_name, category_id, subcategory_id)
- **product_categories** (category_id, category_name)
- **product_subcategories** (subcategory_id, subcategory_name, category_id)
- **customers** (customer_id, customer_name, ...)

**Relationships:**
- orders 1---* order_items
- products 1---* order_items
- product_categories 1---* product_subcategories
- product_categories 1---* products
- product_subcategories 1---* products
- customers 1---* orders 