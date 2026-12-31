-- Customer table: one row per customer, holding the latest recorded purchase.
-- Safe to run again. It does not alter an existing table, so drop the table
-- first if this definition changes.

CREATE TABLE IF NOT EXISTS customer (
    customer_id             integer       PRIMARY KEY,
    age                     smallint      NOT NULL CHECK (age BETWEEN 18 AND 100),
    gender                  text          NOT NULL CHECK (gender IN ('Male', 'Female')),
    item_purchased          text          NOT NULL,
    category                text          NOT NULL CHECK (category IN
                                ('Clothing', 'Accessories', 'Footwear', 'Outerwear')),
    purchase_amount         numeric(10,2) NOT NULL CHECK (purchase_amount > 0),
    location                text          NOT NULL,
    size                    text          NOT NULL CHECK (size IN ('S', 'M', 'L', 'XL')),
    color                   text          NOT NULL,
    season                  text          NOT NULL CHECK (season IN
                                ('Spring', 'Summer', 'Fall', 'Winter')),
    review_rating           numeric(2,1)  NOT NULL CHECK (review_rating BETWEEN 1 AND 5),
    subscription_status     text          NOT NULL CHECK (subscription_status IN ('Yes', 'No')),
    shipping_type           text          NOT NULL,
    discount_applied        text          NOT NULL CHECK (discount_applied IN ('Yes', 'No')),
    previous_purchases      integer       NOT NULL CHECK (previous_purchases >= 0),
    payment_method          text          NOT NULL,
    frequency_of_purchases  text          NOT NULL,
    is_rating_imputed       boolean       NOT NULL,
    age_group               text          NOT NULL CHECK (age_group IN
                                ('Young Adult', 'Adult', 'Middle-Aged', 'Senior')),
    purchase_frequency_days smallint      NOT NULL CHECK (purchase_frequency_days > 0),
    customer_segment        text          NOT NULL CHECK (customer_segment IN
                                ('First-Time', 'New', 'Returning', 'Loyal'))
);

COMMENT ON TABLE customer IS
    'Snapshot of each customer''s latest recorded purchase. Not a transaction history.';
COMMENT ON COLUMN customer.is_rating_imputed IS
    'True when review_rating was missing and filled with the category median.';
COMMENT ON COLUMN customer.purchase_frequency_days IS
    'Representative interval for the frequency label, not an observed gap.';

GRANT SELECT ON customer TO retail_reader;
