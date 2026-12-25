package com.example.news.repository;

import com.example.news.model.Author;
import org.springframework.data.jpa.repository.JpaRepository;

public interface AuthorRepository extends JpaRepository<Author, Long> {
    java.util.List<Author> findAllByOrderByCreatedAtDesc();
}
