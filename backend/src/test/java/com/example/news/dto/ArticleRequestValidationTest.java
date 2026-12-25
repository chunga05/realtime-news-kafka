package com.example.news.dto;

import jakarta.validation.Validation;
import jakarta.validation.Validator;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;

class ArticleRequestValidationTest {

    private final Validator validator =
            Validation.buildDefaultValidatorFactory().getValidator();

    @Test
    void rejectsBlankTitleAndMissingIds() {
        ArticleRequest request = new ArticleRequest(" ", "", null, null, false, null, null, null);

        assertFalse(validator.validate(request).isEmpty());
    }

    @Test
    void acceptsValidRequest() {
        ArticleRequest request =
                new ArticleRequest("Tiêu đề", "Nội dung", 1L, 2L,
                        false, null, null, null);

        assertFalse(!validator.validate(request).isEmpty());
    }
}
